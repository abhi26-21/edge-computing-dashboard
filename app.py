from flask import Flask, request, render_template_string
import random, pandas as pd, matplotlib.pyplot as plt
from collections import deque
import io, base64

app = Flask(__name__)

# CONFIG
EDGE_NODE_PORTS = [8001, 8002]
NUM_USERS_DEFAULT = 5
EDGE_CACHE_SIZE = 2
VIDEO_LINKS = {
    "Video 1": "https://youtu.be/VwN91x5i25g?feature=shared",
    "Video 2": "https://youtu.be/m8eNwVel5xI?feature=shared",
    "Video 3": "https://youtu.be/9BIN99rHOCQ?feature=shared"
}
edge_cache = {port: deque(maxlen=EDGE_CACHE_SIZE) for port in EDGE_NODE_PORTS}

# SIMULATION FUNCTIONS
def simulate_edge_caching(video_list):
    for port in EDGE_NODE_PORTS:
        video = random.choice(video_list)
        if video in edge_cache[port]: edge_cache[port].remove(video)
        edge_cache[port].appendleft(video)
    return {port: list(edge_cache[port]) for port in EDGE_NODE_PORTS}

def simulate_abr_streaming(num_users, video_list):
    streams = {}
    for user in range(1, num_users+1):
        bw = random.randint(2, 10)
        q = "1080p" if bw > 7 else "720p" if bw > 4 else "480p"
        streams[user] = {"Video": random.choice(video_list), "Quality": q, "Bandwidth": bw}
    return streams

def simulate_qos(num_users):
    metrics = {}
    for user in range(1, num_users+1):
        metrics[user] = {
            "Latency(ms)": random.randint(20, 100),
            "Jitter(ms)": random.randint(1, 10),
            "PacketLoss(%)": round(random.uniform(0,5),2),
            "Throughput(Mbps)": round(random.uniform(5,10),2)
        }
    return metrics

def plot_qos(metrics):
    df = pd.DataFrame(metrics).T
    plt.style.use('dark_background') 
    fig, ax = plt.subplots(figsize=(8,4))
    ax.plot(df.index, df["Latency(ms)"], marker='o', color="#ff4c4c", label="Latency")
    ax.plot(df.index, df["Throughput(Mbps)"], marker='x', color="#4cafff", label="Throughput")
    ax.set_xlabel("User", color="#e9ecef")
    ax.set_ylabel("Value", color="#e9ecef")
    ax.set_title("CSA0726 - QoS Metrics", fontsize=16, fontweight="bold", color="#e9ecef")
    ax.tick_params(axis='x', colors='#e9ecef')
    ax.tick_params(axis='y', colors='#e9ecef')
    ax.legend(labelcolor='white')
    ax.grid(True, linestyle="--", alpha=0.5, color="#495057")
    buf = io.BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight', facecolor=fig.get_facecolor())
    buf.seek(0)
    encoded = base64.b64encode(buf.read()).decode('utf-8')
    plt.close(fig)
    plt.style.use('default') 
    return encoded

# HTML TEMPLATE WITH PROFESSIONAL DARK DESIGN
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
<title>CSA0726 Dashboard</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
<style>
body {
    background-color: #212529; /* Dark charcoal background */
    color: #e9ecef; /* Light off-white text */
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif, "Apple Color Emoji", "Segoe UI Emoji", "Segoe UI Symbol";
}
.card {
    border-radius: 15px; 
    box-shadow: 0 4px 12px rgba(0,0,0,0.4);
    background-color: #2c3034;
    border: 1px solid #495057;
}
.card-header {
    background-color: #343a40;
    color: #f8f9fa;
    border-bottom: 1px solid #495057;
    font-size: 1.1rem;
    font-weight: 600;
}
.table {
    color: #e9ecef;
    background-color: #2c3034; /* Ensure table background is dark */
}
.table-striped>tbody>tr:nth-of-type(odd) {
    background-color: #343a40;
}
.table thead th {
    color: #a0aab8; /* Changed heading color to a professional blue-gray */
    border-bottom: 2px solid #495057;
    font-weight: bold; /* Make headings bold */
    text-transform: uppercase; /* Use uppercase for headings */
    letter-spacing: 1px; /* Add letter spacing for a professional look */
    font-size: 0.85rem;
}
.table tbody tr {
    background-color: #2c3034; /* Explicitly set body row background */
    border-color: #495057;
    transition: background-color 0.2s ease-in-out; /* Add smooth transition for hover effect */
}
.table tbody tr:hover {
    background-color: #3d4247; /* Slightly lighter background on hover */
}
.table th, .table td {
    border-color: #495057; /* Consistent dark borders for cells */
}
.form-control {
    background-color: #495057;
    color: #e9ecef;
    border: 1px solid #6c757d;
}
.form-control:focus {
    background-color: #495057;
    color: #e9ecef;
    border-color: #007bff;
    box-shadow: 0 0 0 0.25rem rgba(0, 123, 255, 0.25);
}
.btn-primary {
    background-color: #007bff;
    border-color: #007bff;
}
.btn-primary:hover {
    background-color: #0069d9;
    border-color: #0062cc;
}

.badge {
    color: #f8f9fa !important;
}
.badge-1080p {background-color: #28a745;}
.badge-720p {background-color: #007bff;}
.badge-480p {background-color: #dc3545;}

.badge-latency-low {background-color:#28a745;}
.badge-latency-med {background-color:#ffc107;}
.badge-latency-high {background-color:#dc3545;}

a {
    color: #6cb5ec;
}
a:hover {
    color: #007bff;
}
</style>
</head>
<body>
<div class="container py-4">
<h1 class="mb-4 text-center text-white">CSA0726 - Edge Computing Dashboard</h1>

<!-- Controls -->
<div class="card mb-4">
<div class="card-body">
<form method="post">
<label class="form-label">Number of Users:</label>
<input type="number" name="num_users" value="{{num_users}}" min="1" max="20" class="form-control">
<button class="btn btn-primary mt-2">Run Simulation</button>
</form>
</div></div>

<!-- Edge Caching -->
<div class="card mb-4">
<div class="card-header">1️⃣ Edge Node Caching (LRU)</div>
<div class="card-body">
<table class="table table-striped">
<thead><tr><th>Port</th><th>Cached Videos</th></tr></thead>
<tbody>
{% for port,videos in cache_status.items() %}<tr><td>{{port}}</td><td>{{videos|join(', ')}}</td></tr>{% endfor %}
</tbody></table>
</div></div>

<!-- ABR Streaming -->
<div class="card mb-4">
<div class="card-header">2️⃣ Adaptive Bitrate Streaming</div>
<div class="card-body">
<table class="table table-striped">
<thead><tr><th>User</th><th>Video</th><th>Quality</th><th>Bandwidth</th></tr></thead>
<tbody>
{% for u,d in user_streams.items() %}
<tr>
<td>{{u}}</td>
<td>{{d['Video']}}</td>
<td>
<span class="badge 
{% if d['Quality']=='1080p' %}badge-1080p{% elif d['Quality']=='720p' %}badge-720p{% else %}badge-480p{% endif %}">{{d['Quality']}}</span>
</td>
<td>{{d['Bandwidth']}}</td>
</tr>
{% endfor %}
</tbody></table>
</div></div>

<!-- QoS Metrics -->
<div class="card mb-4">
<div class="card-header">3️⃣ QoS Metrics</div>
<div class="card-body">
<table class="table table-striped">
<thead><tr><th>User</th><th>Latency</th><th>Jitter</th><th>Packet Loss</th><th>Throughput</th></tr></thead>
<tbody>
{% for u,d in qos_metrics.items() %}
<tr>
<td>{{u}}</td>
<td>
<span class="badge {% if d['Latency(ms)']<50 %}badge-latency-low{% elif d['Latency(ms)']<80 %}badge-latency-med{% else %}badge-latency-high{% endif %}">
{{d['Latency(ms)']}}</span>
</td>
<td>{{d['Jitter(ms)']}}</td>
<td>{{d['PacketLoss(%)']}}</td>
<td>{{d['Throughput(Mbps)']}}</td>
</tr>
{% endfor %}
</tbody></table>
</div></div>

<!-- Plot -->
<div class="card mb-4">
<div class="card-header">4️⃣ QoS Plot</div>
<div class="card-body text-center">
<img src="data:image/png;base64,{{plot_url}}" class="img-fluid"/>
</div></div>

<!-- Video Links -->
<div class="card mb-4">
<div class="card-header">🔗 Video Links</div>
<div class="card-body">
<ul>
{% for name,link in video_links.items() %}
<li><a href="{{link}}" target="_blank">{{name}}</a></li>
{% endfor %}
</ul>
</div></div>

<footer class="text-center mt-4 text-secondary">CSA0726 - Project by Abhiram, Siddhartha & Abhiram Krishna</footer>
</div>
</body>
</html>
"""

@app.route("/", methods=["GET","POST"])
def home():
    num_users = NUM_USERS_DEFAULT
    if request.method=="POST":
        num_users=int(request.form.get("num_users",NUM_USERS_DEFAULT))
    video_list=list(VIDEO_LINKS.keys())
    cache_status=simulate_edge_caching(video_list)
    user_streams=simulate_abr_streaming(num_users,video_list)
    qos_metrics=simulate_qos(num_users)
    plot_url=plot_qos(qos_metrics)
    return render_template_string(HTML_TEMPLATE,
                                  num_users=num_users,
                                  cache_status=cache_status,
                                  user_streams=user_streams,
                                  qos_metrics=qos_metrics,
                                  plot_url=plot_url,
                                  video_links=VIDEO_LINKS)

if __name__=="__main__":
    app.run(debug=True)
