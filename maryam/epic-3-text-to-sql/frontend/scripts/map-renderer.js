/**
 * map-renderer.js — E3-M4: Subtasks 151-154
 */
const COORDS={ATL:{lat:33.6407,lon:-84.4277,name:'Atlanta'},BOS:{lat:42.3656,lon:-71.0096,name:'Boston'},CLT:{lat:35.2144,lon:-80.9473,name:'Charlotte'},DEN:{lat:39.8561,lon:-104.6737,name:'Denver'},DFW:{lat:32.8998,lon:-97.0403,name:'Dallas/Fort Worth'},DTW:{lat:42.2124,lon:-83.3534,name:'Detroit'},EWR:{lat:40.6925,lon:-74.1687,name:'Newark'},IAD:{lat:38.9531,lon:-77.4565,name:'Washington Dulles'},JFK:{lat:40.6413,lon:-73.7781,name:'New York JFK'},LAX:{lat:33.9425,lon:-118.4081,name:'Los Angeles'},LGA:{lat:40.7769,lon:-73.8740,name:'New York LaGuardia'},MIA:{lat:25.7959,lon:-80.2870,name:'Miami'},OAK:{lat:37.7213,lon:-122.2208,name:'Oakland'},ORD:{lat:41.9742,lon:-87.9073,name:"Chicago O'Hare"},PHL:{lat:39.8729,lon:-75.2437,name:'Philadelphia'},SFO:{lat:37.6213,lon:-122.3790,name:'San Francisco'}};

function detectGeoColumns(cols){
  const low=cols.map(c=>c.toLowerCase());
  return{hasExplicit:low.some(c=>['lat','lon','latitude','longitude'].includes(c)),hasAirportCodes:low.some(c=>['startingairport','destinationairport','origin','destination'].includes(c))};
}

function getFare(row,cols){
  for(const c of cols){if(['totalfare','fare','price','avg_fare','total_spliced_fare','min_fare'].includes(c.toLowerCase())){const v=parseFloat(row[c]);if(!isNaN(v))return`$${v.toFixed(2)}`;}}return null;
}

function mkIcon(color,size=12){return L.divIcon({className:'',html:`<div style="width:${size}px;height:${size}px;background:${color};border:2px solid rgba(255,255,255,0.9);border-radius:50%;box-shadow:0 2px 8px ${color}60;"></div>`,iconSize:[size,size],iconAnchor:[size/2,size/2]});}

function renderRouteMap(rows,cols,cid){
  const el=document.getElementById(cid);if(!el||typeof L==='undefined')return;
  const low=cols.map(c=>c.toLowerCase());
  const map=L.map(cid,{center:[39.5,-98.35],zoom:4,zoomControl:true,attributionControl:false});
  L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png',{maxZoom:19}).addTo(map);
  const originCol=low.includes('startingairport')?cols[low.indexOf('startingairport')]:low.includes('origin')?cols[low.indexOf('origin')]:null;
  const destCol=low.includes('destinationairport')?cols[low.indexOf('destinationairport')]:low.includes('destination')?cols[low.indexOf('destination')]:null;
  const bounds=[],seen=new Set();
  rows.forEach(row=>{
    const fare=getFare(row,cols);
    if(originCol){const code=String(row[originCol]).toUpperCase().trim(),c=COORDS[code];if(c&&!seen.has(`o-${code}`)){const m=L.marker([c.lat,c.lon],{icon:mkIcon('#0B1F3A',16)}).addTo(map);m.bindTooltip(`<b style="color:#0B1F3A">${code}</b> — ${c.name}<br><small>Origin</small>`,{direction:'top'});bounds.push([c.lat,c.lon]);seen.add(`o-${code}`);}}
    if(destCol){const code=String(row[destCol]).toUpperCase().trim(),c=COORDS[code];if(c){const m=L.marker([c.lat,c.lon],{icon:mkIcon('#C4922A',13)}).addTo(map);m.bindTooltip(`<b style="color:#C4922A">${code}</b> — ${c.name}${fare?`<br><b>${fare}</b>`:''}`,{direction:'top'});if(originCol){const oc=String(row[originCol]).toUpperCase().trim(),oc2=COORDS[oc];if(oc2)L.polyline([[oc2.lat,oc2.lon],[c.lat,c.lon]],{color:'#0B1F3A',weight:1.5,opacity:0.3,dashArray:'4 4'}).addTo(map);}bounds.push([c.lat,c.lon]);}}
  });
  if(bounds.length)map.fitBounds(bounds,{padding:[40,40]});
}

function tryRenderMap(rows,cols,cid){
  const{hasExplicit,hasAirportCodes}=detectGeoColumns(cols);
  if(!hasExplicit&&!hasAirportCodes)return false;
  const el=document.getElementById(cid);if(el){renderRouteMap(rows,cols,cid);return true;}return false;
}
