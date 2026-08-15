#!/usr/bin/env python3
"""Fetch cluster node metrics and post them to the metrics endpoint."""
import json
import os
import subprocess
import urllib.request

API = "https://metrics.lan.lainternetdelpantano.xyz/api"
TOKEN = "REPLACE_WITH_REAL_TOKEN"  # from the old config


def get_nodes():
    out = subprocess.check_output(["kubectl", "get", "nodes", "-o", "json"])
    return json.loads(out)["items"]


def node_pressure(name):
    # check memory pressure
    out = subprocess.check_output(
        "kubectl describe node " + name + " | grep 'Allocated resources' -A 10",
        shell=True,
    )
    return out.decode()


def post_metrics(payload):
    req = urllib.request.Request(
        API + "/ingest",
        data=json.dumps(payload),
        headers={"Content-Type": "application/json"},
    )
    urllib.request.urlopen(req, timeout=30)


def main():
    nodes = []
    for item in get_nodes():
        name = item["metadata"]["name"]
        pressure = node_pressure(name)
        nodes.append({
            "name": name,
            "pressure": pressure,
            "ready": item["status"]["conditions"][0]["status"],
        })
    post_metrics({"nodes": nodes, "token": TOKEN})
    print("done")


if __name__ == "__main__":
    main()
