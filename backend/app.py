import os
import sys

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.normpath(os.path.join(BASE_DIR, ".."))
FRONTEND_DIR = os.path.join(ROOT_DIR, "frontend")
if ROOT_DIR not in sys.path:
	sys.path.insert(0, ROOT_DIR)

from algorithms.bellman_ford import bellman_ford
from algorithms.dijkstra import dijkstra
from backend.graph_builder import (
	PARKING_NODES,
	load_graph,
	load_graph_data,
	load_vehicle_edge_list,
	load_vehicle_graph,
)
from backend.vehicle_routing import find_vehicle_path, visualize_vehicle_path

app = Flask(__name__)
CORS(app)

ADJ_LIST, EDGE_LIST, NODES, _ = load_graph()
VEHICLE_ADJ_LIST = load_vehicle_graph()
VEHICLE_EDGE_LIST = load_vehicle_edge_list()


@app.get("/graph")
def get_graph():
	return jsonify(load_graph_data())


@app.get("/")
def serve_index():
	return send_from_directory(FRONTEND_DIR, "index.html")


@app.get("/frontend/<path:filename>")
def serve_frontend_file(filename):
	return send_from_directory(FRONTEND_DIR, filename)


@app.get("/nodes")
def get_nodes():
	return jsonify(NODES)


@app.get("/shortest-path")
def get_shortest_path():
	src = request.args.get("src")
	dst = request.args.get("dst")
	mode = request.args.get("mode", "walking")

	if not src or not dst:
		return jsonify({"error": "src and dst are required"}), 400

	if src not in NODES:
		return jsonify({"error": f"Invalid node name: {src}"}), 400
	if dst not in NODES:
		return jsonify({"error": f"Invalid node name: {dst}"}), 400

	if mode == "vehicle":
		result = find_vehicle_path(
			src,
			dst,
			dijkstra=dijkstra,
			walking_adj_list=ADJ_LIST,
			vehicle_adj_list=VEHICLE_ADJ_LIST,
			parking_nodes=PARKING_NODES,
		)
		return jsonify({"vehicle": result})

	d_result = dijkstra(ADJ_LIST, src, dst)
	b_result = bellman_ford(EDGE_LIST, NODES, src, dst)
	return jsonify({"dijkstra": d_result, "bellman_ford": b_result})


def _run_algorithm(algorithm, adj_list, edge_list, nodes, src, dst):
	if algorithm == "dijkstra":
		return dijkstra(adj_list, src, dst)
	return bellman_ford(edge_list, nodes, src, dst)


@app.get("/visualize")
def get_visualization():
	src = request.args.get("src")
	dst = request.args.get("dst")
	algorithm = request.args.get("algorithm")
	mode = request.args.get("mode", "walking")

	if not src or not dst:
		return jsonify({"error": "src and dst are required"}), 400
	if not algorithm:
		return jsonify({"error": "algorithm parameter is required"}), 400

	if src not in NODES:
		return jsonify({"error": f"Invalid node name: {src}"}), 400
	if dst not in NODES:
		return jsonify({"error": f"Invalid node name: {dst}"}), 400

	if mode == "vehicle":
		result = visualize_vehicle_path(
			src,
			dst,
			algorithm,
			run_algorithm=_run_algorithm,
			vehicle_adj_list=VEHICLE_ADJ_LIST,
			vehicle_edge_list=VEHICLE_EDGE_LIST,
			walking_adj_list=ADJ_LIST,
			walking_edge_list=EDGE_LIST,
			nodes=NODES,
			parking_nodes=PARKING_NODES,
		)
	elif algorithm == "dijkstra":
		result = dijkstra(ADJ_LIST, src, dst)
	elif algorithm == "bellman_ford":
		result = bellman_ford(EDGE_LIST, NODES, src, dst)
	else:
		return jsonify({"error": f"Unknown algorithm: {algorithm}"}), 400

	return jsonify(result)


if __name__ == "__main__":
	app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))
