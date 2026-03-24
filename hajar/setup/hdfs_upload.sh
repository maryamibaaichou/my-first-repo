#!/bin/bash
# Step 1: Fix network
sudo ip link set ens33 up
sudo dhclient ens33

# Step 2: Start Hadoop
hdfs --daemon start namenode
hdfs --daemon start datanode
yarn --daemon start resourcemanager
yarn --daemon start nodemanager

# Step 3: Create HDFS folders
hdfs dfs -mkdir -p /data/aviation/flights
hdfs dfs -mkdir -p /data/aviation/airports
hdfs dfs -mkdir -p /data/aviation/runways
hdfs dfs -mkdir -p /data/aviation/countries
hdfs dfs -mkdir -p /data/aviation/regions
hdfs dfs -mkdir -p /data/aviation/results

# Step 4: Upload CSVs
hdfs dfs -put /home/haji/itineraries_sample.csv /data/aviation/flights/
hdfs dfs -put /home/haji/airports.csv /data/aviation/airports/
hdfs dfs -put /home/haji/runways.csv /data/aviation/runways/
hdfs dfs -put /home/haji/countries.csv /data/aviation/countries/
hdfs dfs -put /home/haji/regions.csv /data/aviation/regions/
hdfs dfs -chmod -R o+w /data/aviation
