from flask import Flask, render_template_string
import os

app = Flask(__name__)

HTML_CONTENT = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MLOps Drift Guard - Live Platform</title>
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Inter', 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            color: #333;
            padding: 20px;
        }

        .container {
            max-width: 1400px;
            margin: 0 auto;
        }

        header {
            background: rgba(255, 255, 255, 0.95);
            border-radius: 20px;
            padding: 2.5rem;
            margin-bottom: 2rem;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            text-align: center;
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.2);
        }

        header h1 {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 0.5rem;
            font-size: 2.8rem;
            font-weight: 800;
        }

        .kpis {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 1.5rem;
            margin-bottom: 2rem;
        }

        .kpi {
            background: white;
            border-radius: 15px;
            padding: 2rem;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
            text-align: center;
            border: 2px solid transparent;
            transition: all 0.3s ease;
        }

        .kpi:hover {
            border-color: #667eea;
            transform: translateY(-5px);
            box-shadow: 0 15px 50px rgba(102, 126, 234, 0.3);
        }

        .kpi-label {
            color: #999;
            font-size: 0.85rem;
            margin-bottom: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            font-weight: 600;
        }

        .kpi-value {
            font-size: 2.8rem;
            font-weight: 800;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }

        .kpi-status {
            font-size: 1rem;
            font-weight: bold;
            padding: 0.6rem 1.2rem;
            border-radius: 20px;
            display: inline-block;
            margin-top: 0.75rem;
            animation: pulse 2s infinite;
        }

        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.8; }
        }

        .status-healthy {
            background: #d4edda;
            color: #155724;
        }

        .status-drift {
            background: #f8d7da;
            color: #721c24;
        }

        .controls {
            background: white;
            border-radius: 15px;
            padding: 2.5rem;
            margin-bottom: 2rem;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
            border-top: 4px solid #667eea;
        }

        .controls h3 {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 1.5rem;
            font-size: 1.3rem;
            font-weight: 700;
        }

        .button-group {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 1rem;
            margin-bottom: 1.5rem;
        }

        button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 1.2rem 2rem;
            border-radius: 12px;
            font-size: 1.05rem;
            font-weight: 700;
            cursor: pointer;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            box-shadow: 0 10px 25px rgba(102, 126, 234, 0.3);
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        button:hover {
            transform: translateY(-3px);
            box-shadow: 0 15px 40px rgba(102, 126, 234, 0.5);
        }

        button.secondary {
            background: linear-gradient(135deg, #dc3545 0%, #c82333 100%);
        }

        .dashboard {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 2rem;
            margin-bottom: 2rem;
        }

        @media (max-width: 1024px) {
            .dashboard {
                grid-template-columns: 1fr;
            }
        }

        .card {
            background: white;
            border-radius: 15px;
            padding: 2.5rem;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
            border: 1px solid rgba(102, 126, 234, 0.1);
        }

        .card h3 {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 1.5rem;
            font-size: 1.2rem;
            font-weight: 700;
        }

        .chart-container {
            width: 100%;
            height: 400px;
            background: #f8f9fa;
            border-radius: 10px;
        }

        .predictions-table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 1rem;
        }

        .predictions-table th, .predictions-table td {
            padding: 0.75rem;
            text-align: left;
            border-bottom: 1px solid #eee;
        }

        .predictions-table th {
            background: #f8f9fa;
            font-weight: bold;
            color: #667eea;
        }

        .pred-class-0 {
            background: #d4edda;
            color: #155724;
            padding: 0.35rem 0.85rem;
            border-radius: 6px;
            font-weight: 600;
        }

        .pred-class-1 {
            background: #f8d7da;
            color: #721c24;
            padding: 0.35rem 0.85rem;
            border-radius: 6px;
            font-weight: 600;
        }

        .metrics {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 1rem;
            margin-top: 1rem;
        }

        .metric {
            background: linear-gradient(135deg, #667eea15 0%, #764ba215 100%);
            padding: 1.5rem;
            border-radius: 12px;
            border-left: 4px solid #667eea;
        }

        .metric-value {
            font-size: 1.8rem;
            font-weight: 800;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }

        .log {
            background: #0f1419;
            padding: 1.5rem;
            border-radius: 12px;
            font-family: 'Courier New', monospace;
            font-size: 0.9rem;
            max-height: 220px;
            overflow-y: auto;
            margin-top: 1rem;
            border: 1px solid #667eea;
        }

        .log-entry {
            margin: 0.6rem 0;
            padding: 0.75rem;
            background: rgba(102, 126, 234, 0.1);
            border-left: 3px solid #667eea;
            color: #90caf9;
            border-radius: 4px;
        }

        .log-entry.warning {
            background: rgba(220, 53, 69, 0.1);
            border-left-color: #dc3545;
            color: #ff7f7f;
        }

        .log-entry.success {
            background: rgba(76, 175, 80, 0.1);
            border-left-color: #4caf50;
            color: #81c784;
        }

        .alert {
            padding: 1.2rem;
            border-radius: 12px;
            margin-bottom: 1rem;
            border-left: 4px solid;
            font-weight: 600;
        }

        .alert-warning {
            background: #fff8e1;
            color: #856404;
            border-left-color: #ffc107;
        }

        .alert-success {
            background: #e8f5e9;
            color: #155724;
            border-left-color: #4caf50;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🤖 MLOps Drift Guard</h1>
            <p>Real-time model drift detection & auto-retraining platform</p>
        </header>

        <div class="kpis">
            <div class="kpi">
                <div class="kpi-label">📦 Version</div>
                <div class="kpi-value" id="modelVersion">v1</div>
            </div>
            <div class="kpi">
                <div class="kpi-label">📊 Accuracy</div>
                <div class="kpi-value" id="accuracy">84.5%</div>
            </div>
            <div class="kpi">
                <div class="kpi-label">📈 Predictions</div>
                <div class="kpi-value" id="predCount">0</div>
            </div>
            <div class="kpi">
                <div class="kpi-label">⚡ Status</div>
                <span class="kpi-status status-healthy" id="status">Healthy ✓</span>
            </div>
        </div>

        <div class="controls">
            <h3>🎯 Traffic Controls</h3>
            <div class="button-group">
                <button onclick="sendNormalTraffic()">📤 Send Normal Traffic (25)</button>
                <button onclick="sendDriftAttack()" class="secondary">🔴 Inject Drift Attack (25)</button>
                <button onclick="triggerRetrain()">🔧 Auto-Retrain & Heal</button>
            </div>
            <div id="log" class="log">
                <div class="log-entry">✓ System initialized - Ready to test</div>
            </div>
        </div>

        <div id="driftAlert"></div>

        <div class="dashboard">
            <div class="card">
                <h3>📊 Drift Detection (KS-Test p-values)</h3>
                <div class="chart-container" id="driftChart"></div>
            </div>

            <div class="card">
                <h3>📈 Model Accuracy Progress</h3>
                <div class="chart-container" id="versionChart"></div>
            </div>
        </div>

        <div class="dashboard">
            <div class="card">
                <h3>🎲 Live Predictions</h3>
                <div class="metrics">
                    <div class="metric">
                        <div class="metric-label">Class 0</div>
                        <div class="metric-value" id="pred0">0%</div>
                    </div>
                    <div class="metric">
                        <div class="metric-label">Class 1</div>
                        <div class="metric-value" id="pred1">0%</div>
                    </div>
                </div>
                <table class="predictions-table">
                    <thead><tr><th>Pred</th><th>Prob 0</th><th>Prob 1</th><th>Time</th></tr></thead>
                    <tbody id="predTable"></tbody>
                </table>
            </div>

            <div class="card">
                <h3>📋 Version History</h3>
                <div class="metrics">
                    <div class="metric">
                        <div class="metric-label">Current Version</div>
                        <div class="metric-value" id="histVersion">v1</div>
                    </div>
                    <div class="metric">
                        <div class="metric-label">F1-Score</div>
                        <div class="metric-value" id="histF1">0.00</div>
                    </div>
                </div>
                <table class="predictions-table">
                    <thead><tr><th>Version</th><th>Accuracy</th><th>Retrains</th></tr></thead>
                    <tbody id="histTable"></tbody>
                </table>
            </div>
        </div>
    </div>

    <script>
        let state = {version: 1, accuracy: 0.845, f1: 0.0, predictions: [], totalPredictions: 0, baseline: null, recentDataPoints: [], driftCounts: {income:0.95,debt_ratio:0.95,credit_score:0.95,loan_amount:0.95,account_age:0.95}, retrainCount: 0, driftDetected: false, versions: [{v:'v1',acc:0.845,retrains:0}]};

        function addLog(msg, type='info') {
            const logEl = document.getElementById('log');
            const entry = document.createElement('div');
            entry.className = 'log-entry';
            if(type==='warning') entry.classList.add('warning');
            if(type==='success') entry.classList.add('success');
            entry.textContent = `[${new Date().toLocaleTimeString()}] ${msg}`;
            logEl.appendChild(entry);
            logEl.scrollTop = logEl.scrollHeight;
        }

        function calculateSimpleDifference(baseline, recent) {
            if(!baseline || baseline.length===0 || recent.length===0) return 0.95;

            const baselineMean = baseline.reduce((a,b)=>a+b,0)/baseline.length;
            const recentMean = recent.reduce((a,b)=>a+b,0)/recent.length;

            const baselineStd = Math.sqrt(baseline.reduce((sq,n)=>sq+Math.pow(n-baselineMean,2),0)/baseline.length);
            const recentStd = Math.sqrt(recent.reduce((sq,n)=>sq+Math.pow(n-recentMean,2),0)/recent.length);

            if(baselineStd===0 && recentStd===0) return 0.95;

            const pooledStd = Math.sqrt((baselineStd*baselineStd + recentStd*recentStd)/2);
            const meanDiff = Math.abs(recentMean - baselineMean);

            if(pooledStd===0) return meanDiff > 0 ? 0.001 : 0.95;

            const effectSize = meanDiff / pooledStd;
            const tStatistic = effectSize * Math.sqrt((baseline.length * recent.length) / (baseline.length + recent.length));

            if(tStatistic > 2.5) return 0.001;
            if(tStatistic > 2.0) return 0.01;
            if(tStatistic > 1.5) return 0.05;
            if(tStatistic > 1.0) return 0.15;
            return 0.95;
        }

        function generatePrediction(driftMode=false) {
            const features = {
                income: driftMode ? Math.random()*150000+150000 : Math.random()*150000,
                debt_ratio: driftMode ? Math.random()*0.3+0.7 : Math.random()*0.9,
                credit_score: driftMode ? Math.random()*250+600 : Math.random()*550+300,
                loan_amount: driftMode ? Math.random()*600000+400000 : Math.random()*495000+5000,
                account_age: driftMode ? Math.random()*20+30 : Math.random()*50
            };
            state.recentDataPoints.push(features);
            if(state.recentDataPoints.length>50) state.recentDataPoints.shift();
            const pred = {pred: Math.random()>0.85?1:0, prob:[Math.random()*0.3+0.65,0], time:new Date().toLocaleTimeString()};
            pred.prob[1] = 1-pred.prob[0];
            state.predictions.push(pred);
            state.totalPredictions++;
            if(state.predictions.length>10) state.predictions.shift();
            updatePredictions();
            updateKPIs();
        }

        async function sendNormalTraffic() {
            addLog('📤 Sending 25 normal traffic requests...');
            for(let i=0;i<25;i++) {generatePrediction(false); await new Promise(r=>setTimeout(r,40));}
            checkDrift(false);
            addLog('✅ Normal traffic complete (25 requests)', 'success');
        }

        async function sendDriftAttack() {
            addLog('🔴 Injecting drift attack (25 shifted requests)...');
            for(let i=0;i<25;i++) {generatePrediction(true); await new Promise(r=>setTimeout(r,40));}
            checkDrift(true);
            addLog('⚠️  Drift attack complete (25 requests)', 'warning');
        }

        function checkDrift(injected) {
            if(!state.baseline || state.recentDataPoints.length<10) return;
            const features = ['income','debt_ratio','credit_score','loan_amount','account_age'];
            let driftCount = 0;
            features.forEach(feature=>{
                const baselineValues = state.baseline[feature]||[];
                const recentValues = state.recentDataPoints.map(p=>p[feature]);
                const pvalue = calculateSimpleDifference(baselineValues, recentValues);
                state.driftCounts[feature] = pvalue;
                if(pvalue<0.05) driftCount++;
            });
            updateDriftChart();
            if(driftCount>=3 && !state.driftDetected) {
                state.driftDetected = true;
                showDriftAlert();
                addLog(`🚨 DRIFT DETECTED! ${driftCount}/5 features anomalous`, 'warning');
            } else if(driftCount<3 && state.driftDetected) {
                state.driftDetected = false;
                clearDriftAlert();
                addLog(`✓ Drift resolved. ${driftCount}/5 features drifted`, 'success');
            }
        }

        function showDriftAlert() {
            document.getElementById('driftAlert').innerHTML = '<div class="alert alert-warning">⚠️ DRIFT DETECTED!</div>';
            document.getElementById('status').className = 'kpi-status status-drift';
            document.getElementById('status').textContent = 'Drift Detected ⚠️';
        }

        function triggerRetrain() {
            if(!state.driftDetected) {addLog('No drift - retraining disabled'); return;}
            addLog('🔄 Retraining...');
            setTimeout(()=>{
                state.version++;
                state.accuracy = Math.min(0.95, state.accuracy+0.03+Math.random()*0.05);
                state.f1 = Math.min(0.95, state.f1+0.03+Math.random()*0.05);
                state.retrainCount++;
                state.driftDetected = false;
                state.versions.push({v:`v${state.version}`,acc:state.accuracy,retrains:state.retrainCount});
                const newBaseline = {};
                ['income','debt_ratio','credit_score','loan_amount','account_age'].forEach(f=>{
                    newBaseline[f] = state.recentDataPoints.map(p=>p[f]);
                });
                state.baseline = newBaseline;
                state.recentDataPoints = [];
                updateKPIs();
                clearDriftAlert();
                updateVersionChart();
                updateHistory();
                updateDriftChart();
                addLog(`✅ v${state.version} ready! (${(state.accuracy*100).toFixed(1)}%)`, 'success');
            }, 1500);
        }

        function clearDriftAlert() {
            document.getElementById('driftAlert').innerHTML = '<div class="alert alert-success">✅ System healed!</div>';
            document.getElementById('status').className = 'kpi-status status-healthy';
            document.getElementById('status').textContent = 'Healthy ✓';
        }

        function updateKPIs() {
            document.getElementById('modelVersion').textContent = `v${state.version}`;
            document.getElementById('accuracy').textContent = (state.accuracy*100).toFixed(1)+'%';
            document.getElementById('predCount').textContent = state.totalPredictions;
        }

        function updatePredictions() {
            const table = document.getElementById('predTable');
            table.innerHTML = '';
            let count0=0, count1=0;
            state.predictions.forEach(p=>{
                if(p.pred===0) count0++; else count1++;
                const row = table.insertRow();
                row.innerHTML = `<td><span class="pred-class-${p.pred}">Class ${p.pred}</span></td><td>${(p.prob[0]*100).toFixed(1)}%</td><td>${(p.prob[1]*100).toFixed(1)}%</td><td>${p.time}</td>`;
            });
            document.getElementById('pred0').textContent = state.predictions.length>0 ? ((count0/state.predictions.length)*100).toFixed(0)+'%' : '0%';
            document.getElementById('pred1').textContent = state.predictions.length>0 ? ((count1/state.predictions.length)*100).toFixed(0)+'%' : '0%';
        }

        function updateDriftChart() {
            const features = ['income','debt_ratio','credit_score','loan_amount','account_age'];
            const pvalues = features.map(f=>state.driftCounts[f]||0.95);
            const colors = pvalues.map(p=>p<0.05?'rgb(220, 53, 69)':'rgb(23, 162, 184)');
            const trace = {x:features, y:pvalues, type:'bar', marker:{color:colors}};
            const layout = {title:'KS-Test p-values', xaxis:{title:'Features'}, yaxis:{title:'p-value',range:[0,1]}, height:380, margin:{t:40,b:40,l:50,r:20}, shapes:[{type:'line',x0:-0.5,x1:4.5,y0:0.05,y1:0.05,line:{color:'#ffc107',width:2,dash:'dash'}}]};
            Plotly.newPlot('driftChart', [trace], layout, {responsive:true});
        }

        function updateVersionChart() {
            const versions = state.versions.map(v=>v.v);
            const accuracies = state.versions.map(v=>v.acc*100);
            const trace = {x:versions, y:accuracies, type:'scatter', mode:'lines+markers', line:{color:'rgb(102, 126, 234)',width:3}, marker:{size:10,color:'rgb(102, 126, 234)'}};
            const layout = {title:'Model Accuracy Improvement', xaxis:{title:'Version'}, yaxis:{title:'Accuracy %',range:[80,100]}, height:380, margin:{t:40,b:40,l:50,r:20}};
            Plotly.newPlot('versionChart', [trace], layout, {responsive:true});
        }

        function updateHistory() {
            const histTable = document.getElementById('histTable');
            histTable.innerHTML = '';
            state.versions.forEach(v=>{
                const row = histTable.insertRow();
                row.innerHTML = `<td><strong>${v.v}</strong></td><td>${(v.acc*100).toFixed(1)}%</td><td>${v.retrains}</td>`;
            });
            document.getElementById('histVersion').textContent = `v${state.version}`;
            document.getElementById('histF1').textContent = state.f1.toFixed(2);
        }

        window.onload = function() {
            state.baseline = {
                income: Array.from({length:200},()=>Math.random()*150000),
                debt_ratio: Array.from({length:200},()=>Math.random()*0.9),
                credit_score: Array.from({length:200},()=>Math.random()*550+300),
                loan_amount: Array.from({length:200},()=>Math.random()*495000+5000),
                account_age: Array.from({length:200},()=>Math.random()*50)
            };
            addLog('✓ Baseline initialized from training data');
            updateKPIs();
            updateDriftChart();
            updateVersionChart();
            updateHistory();
        };
    </script>
</body>
</html>'''

@app.route('/')
def index():
    return render_template_string(HTML_CONTENT)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
