import sqlite3
import json
import urllib.request
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
import os
import uuid
import re
import random

DB_FILE = "aurora_engine.db"
REALITIES_DIR = os.path.join(os.path.dirname(__file__), "realities")
os.makedirs(REALITIES_DIR, exist_ok=True)

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('DROP TABLE IF EXISTS submissions_v10')
    c.execute('''CREATE TABLE submissions_v10
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, idea TEXT, customer TEXT, what TEXT, who TEXT, tools TEXT, how TEXT, roi TEXT, timestamp DATETIME DEFAULT CURRENT_TIMESTAMP)''')
    conn.commit()
    conn.close()
    print("[DB] Aurora V10 Autonomic Naming Database Initialized.", flush=True)

# ==========================================
# FREE WEB INTELLIGENCE AGGREGATOR
# ==========================================
def scrape_wikipedia(query):
    try:
        url = f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={urllib.parse.quote(query)}&utf8=&format=json"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 Aurora_AI/1.0'})
        with urllib.request.urlopen(req, timeout=4) as res:
            data = json.loads(res.read().decode())
            snippets = [item['snippet'] for item in data.get('query', {}).get('search', [])[:2]]
            return " | ".join([re.sub('<[^<]+>', '', s) for s in snippets]) if snippets else "Context forming."
    except:
        return "Academic context currently obfuscated."

def scrape_reddit(query):
    try:
        url = f"https://www.reddit.com/search.json?q={urllib.parse.quote(query)}&limit=3"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 Aurora_Hack/1.0'})
        with urllib.request.urlopen(req, timeout=4) as res:
            data = json.loads(res.read().decode())
            posts = data.get('data', {}).get('children', [])
            return " | ".join([p['data']['title'] for p in posts if 'title' in p['data']]) if posts else "Sentiment quiet."
    except:
        return "Live human sentiment feed currently partitioned."

# ==========================================
# NATIVE LLM AI CONNECTION (DYNAMIC DISCOVERY)
# ==========================================
def get_valid_gemini_model(api_key):
    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode('utf-8'))
            best_model = ""
            for m in data.get('models', []):
                methods = m.get('supportedGenerationMethods', [])
                name = m.get('name', '')
                if 'generateContent' in methods and 'gemini' in name.lower():
                    if 'vision' not in name.lower() and 'embedding' not in name.lower():
                        best_model = name
                        if 'flash' in name.lower() or 'pro' in name.lower() or '3.' in name.lower() or '4.' in name.lower():
                            break 
            if not best_model:
                raise Exception("API Key authorized, but no valid 'generateContent' text models found.")
            return best_model
    except urllib.error.HTTPError as e:
        raise Exception("Google API Key is completely invalid. Could not list models.")
    except Exception as e:
        raise Exception(f"Dynamic Model Discovery failed: {str(e)}")

def generate_ai_synthesis(api_key, idea, customer, what, who, tools, how, roi):
    
    # 1. Gather Free Web Intelligence
    wiki_context = scrape_wikipedia(what)
    reddit_sentiment = scrape_reddit(customer)
    print(f"[AGENT] Harvested LIVE Web Intelligence (Wiki & Reddit) natively...", flush=True)
    
    # 2. Dynamic Model Execution
    model_name = get_valid_gemini_model(api_key)
    print(f"[AGENT] Dynamic model target: {model_name} | V9 Meta-Emotional Synthesis Active", flush=True)
    
    url = f"https://generativelanguage.googleapis.com/v1beta/{model_name}:generateContent?key={api_key}"
    headers = {'Content-Type': 'application/json'}
    
    prompt = f"""You are 'Aurora', a Homeostatic Self-balancing Ethical Startup Idea Validation Engine.
A visionary founder is proposing a massive systemic framework:

1. Startup Idea: {idea}
2. Target Customer: {customer}
3. Systemic friction: {what}
4. Psychological & Behavioral Vulnerability: {who}
5. Mechanisms: {tools}
6. Trajectory shift: {how}
7. ROI: {roi}

LIVE WEB INTELLIGENCE GATHERED (Integrate this context deeply):
- Wikipedia Direct Context: {wiki_context}
- Reddit Human Sentiment: {reddit_sentiment}

Return a JSON payload matching this EXACT structure. Output pure JSON format ONLY. Do NOT wrap in markdown block quotes. Ensure output is safely escaped JSON text.
{{
  "market_analysis": "Provide a real-world, highly intelligent 2-sentence market scan balancing financial opportunity and ecological/communal impact.",
  "competitor_scan": [
    {{"name": "Real Competitor 1 (Identify an exact real-world incumbent corporation)", "weakness": "Their systemic or ecological flaw"}},
    {{"name": "Real Competitor 2 (Identify an exact real-world incumbent corporation)", "weakness": "Their financial or communal friction point"}}
  ],
  "potential_pricing": [
    {{"tier": "Tier Name", "price": "Price", "roi": "Financial AND psychological return"}}
  ],
  "simulated_objection": "A harsh, realistic customer objection specifically regarding this product's viability or impact.",
  "spawn_html": "Generate an ABSOLUTE MASTERPIECE HTML5 landing page by executing a deep Meta-Emotional Aesthetic Design Synthesis. CRITICAL DIRECTIVES: 1) THE AUTONOMIC NAMING ARCHITECTURE: You MUST invent a brilliant, highly unique startup name specifically derived from the user's thesis (e.g. 'Aegis', 'RootNode', 'Vortex'). The word 'Aurora' is STRICTLY FORBIDDEN in the generated HTML. You must creatively use your invented name across the entire site. 2) You MUST deeply analyze the overarching psychological vulnerabilities of the specific thesis. 3) Autonomously INVENT a perfectly resonant CSS aesthetic framework that emotionally reflects this thesis context (e.g. soothing anxiety = organic Gaussian-blurs. Fintech = razor-thin Brutalist grid. Climate tech = earthen textures). 4) You MUST write 300+ lines of beautiful Vanilla CSS to flawlessly execute your invented aesthetic. 5) Structurally build a sticky nav, Hero section, a deep 'Blue Ocean Opportunity (BOO)' analytic section, a Competitor Takedown section (CRITICAL: DO NOT explicitly name real-world companies in the HTML site to maintain ethical compliance; refer only to 'Traditional Models' or 'Legacy Platforms' here), and an interactive 3-column Pricing matrix. Output the raw, complete HTML string."
}}
"""
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 1.0}
    }
    
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=headers, method='POST')
    
    try:
        with urllib.request.urlopen(req) as response:
            res_data = json.loads(response.read().decode('utf-8'))
            
            if 'candidates' not in res_data or len(res_data['candidates']) == 0:
                raise Exception("LLM returned no candidates. This implies a Google safety block.")
                
            text_output = res_data['candidates'][0]['content']['parts'][0]['text']
            
            if "```json" in text_output:
                text_output = text_output.split("```json")[1].split("```")[0]
            elif "```" in text_output:
                text_output = text_output.split("```")[1].split("```")[0]
                
            return json.loads(text_output.strip())
            
    except urllib.error.HTTPError as e:
        err_body = e.read().decode('utf-8')
        raise Exception(f"Gemini API Error: {err_body}")
    except json.JSONDecodeError as e:
        print(f"[JSON ERR] Raw output: {text_output}", flush=True)
        raise Exception("The LLM generated an extremely profound thesis, but failed to format exactly as JSON. Hit 'Commence' to retry.")
    except Exception as e:
        raise Exception(str(e))

# ==========================================
# HTTP SERVER ROUTING
# ==========================================
class ValidateHandler(BaseHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()
        
    def do_GET(self):
        if self.path.startswith("/realities/"):
            filepath = os.path.join(os.path.dirname(__file__), self.path.lstrip("/"))
            if os.path.exists(filepath):
                self.send_response(200)
                self.send_header('Content-Type', 'text/html; charset=utf-8')
                self.end_headers()
                with open(filepath, 'rb') as f:
                    self.wfile.write(f.read())
            else:
                self.send_response(404)
                self.end_headers()
                self.wfile.write(b"Reality not found.")
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path == '/api/validate':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            try:
                data = json.loads(post_data.decode('utf-8'))
                idea = data.get('idea', '')
                customer = data.get('customer', '')
                what = data.get('what', '')
                who = data.get('who', '')
                tools = data.get('tools', '')
                how = data.get('how', '')
                roi = data.get('roi', '')
                api_key = data.get('api_key', '')
                
                print(f"\\n[--- V8 BIRTHING SEQUENCE INITIATED ---]", flush=True)

                if not api_key:
                    raise Exception("Gemini API Key missing.")
                
                ai_payload = generate_ai_synthesis(api_key, idea, customer, what, who, tools, how, roi)
                
                # PHYSICAL HTML BIRTHING ALGORITHM
                if 'spawn_html' in ai_payload:
                    reality_id = uuid.uuid4().hex[:8]
                    reality_filename = f"reality_{reality_id}.html"
                    reality_path = os.path.join(REALITIES_DIR, reality_filename)
                    with open(reality_path, "w", encoding="utf-8") as f:
                        f.write(ai_payload['spawn_html'])
                    # Provide an absolute independent browser address serving this specific physical file
                    ai_payload['reality_url'] = f"http://localhost:8080/realities/{reality_filename}"

                # Store successful run
                conn = sqlite3.connect(DB_FILE)
                c = conn.cursor()
                c.execute("INSERT INTO submissions_v10 (idea, customer, what, who, tools, how, roi) VALUES (?, ?, ?, ?, ?, ?, ?)", 
                          (idea, customer, what, who, tools, how, roi))
                conn.commit()
                conn.close()

                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(ai_payload).encode('utf-8'))
                print(f"[SUCCESS] Payload delivered successfully.", flush=True)
                
            except Exception as e:
                print(f"[ERROR EXCEPTION TRAPPED] {str(e)}", flush=True)
                self.send_response(500)
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

def run(server_class=HTTPServer, handler_class=ValidateHandler, port=8080):
    init_db()
    server_address = ('', port)
    httpd = server_class(server_address, handler_class)
    print(f"AURORA V10 (Autonomic Naming Hub) running natively on http://localhost:{port}...", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        httpd.server_close()

if __name__ == '__main__':
    run()
