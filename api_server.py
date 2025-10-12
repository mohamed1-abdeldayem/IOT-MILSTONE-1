from flask import Flask, request, jsonify

app = Flask(__name__)

# هنا هنخزن آخر بيانات
latest_data = {}

# Endpoint واحد يستقبل POST ويرجع GET
@app.route("/solar_data", methods=["POST", "GET"])
def solar_data():
    global latest_data
    if request.method == "POST":
        # استقبال البيانات الجديدة من script
        latest_data = request.json
        return jsonify({"status": "ok"})
    elif request.method == "GET":
        # رجع آخر البيانات
        if latest_data:
            return jsonify(latest_data)
        else:
            return jsonify({"status": "no_data"}), 404

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
