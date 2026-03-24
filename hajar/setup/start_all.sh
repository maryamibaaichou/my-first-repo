#!/bin/bash
# Run this every time you start working

# Fix network
sudo ip link set ens33 up
sudo dhclient ens33

# Start Hadoop
hdfs --daemon start namenode
hdfs --daemon start datanode
yarn --daemon start resourcemanager
yarn --daemon start nodemanager

# Start Hive
export HIVE_HOME=/opt/apache-hive-4.0.1
nohup /opt/apache-hive-4.0.1/bin/hive --service metastore > /tmp/metastore.log 2>&1 &
nohup /opt/apache-hive-4.0.1/bin/hiveserver2 > /tmp/hiveserver2.log 2>&1 &

# Start Zeppelin
/usr/local/zeppelin/bin/zeppelin-daemon.sh start

echo "All services started! Open http://192.168.33.128:8080"
