from fastapi import APIRouter, HTTPException
from app.schemas.query import QueryRequest, QueryResponse
from app.services.hms_service import HMSService
from app.services.llm_service import LLMService
from app.services.hive_execution_service import HiveExecutionService
import logging

router = APIRouter()
llm_service = LLMService()

MAX_RETRIES = 3


@router.post("/text_to_hql", response_model=QueryResponse)
def generate_and_execute_sql(request: QueryRequest):
    try:
        # Step 1: Fetch schema from Hive Metastore
        schema = HMSService.fetch_schema(request.db_name, request.target_tables)
        if not schema.strip():
            raise ValueError("Failed to retrieve schema. Check database and table names.")

        hql_query = None
        last_error = None
        correction_attempts = 0

        # Step 2 + E3-H3: Self-correction loop — up to 3 retries
        for attempt in range(MAX_RETRIES):
            try:
                # Generate HQL — on retry, pass the error context
                error_context = f"HQL: {hql_query}\nError: {last_error}" if last_error else None
                hql_query = llm_service.generate_hql(schema, request.user_query, error_context)

                # Log correction attempts
                if attempt > 0:
                    logging.info(f"CORRECTION attempt={attempt} query={request.user_query} hql={hql_query} error={last_error}")

                # Step 3: Execute the query
                columns, data, exec_time = HiveExecutionService.execute_query(hql_query)

                # Success
                return QueryResponse(
                    status="success",
                    db_name=request.db_name,
                    used_tables=request.target_tables if request.target_tables else "All",
                    user_query=request.user_query,
                    generated_hql=hql_query,
                    data=data,
                    columns=columns,
                    execution_time_ms=exec_time,
                    correction_attempts=attempt
                )

            except ValueError as ve:
                raise HTTPException(status_code=400, detail=str(ve))
            except Exception as e:
                last_error = str(e)
                correction_attempts = attempt + 1
                logging.info(f"Attempt {attempt + 1} failed: {last_error}")
                if attempt == MAX_RETRIES - 1:
                    # All retries exhausted — surface clean error to user
                    raise HTTPException(
                        status_code=500,
                        detail=f"Query failed after {MAX_RETRIES} attempts. Last error: {last_error}"
                    )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Execution failed: {str(e)}")

@router.get("/health")
def health_check():
    return {"status": "ok", "service": "Flight Aviation Text-to-SQL API"}


@router.get("/schema")
def get_schema(db_name: str = "aviation", tables: str = "flights,airports,runways"):
    target_tables = [t.strip() for t in tables.split(",")]
    schema = HMSService.fetch_schema(db_name, target_tables)
    return {"schema": schema}

