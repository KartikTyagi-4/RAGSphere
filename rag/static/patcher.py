"""
One-shot patcher: makes the Tools tab show fetched output (weather, wikipedia,
news, scrape) directly on the web page.

Run once:  python apply_tool_output_patch.py
"""
import os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SERVER = os.path.join(ROOT, "rag", "agent_server.py")
INDEX  = os.path.join(ROOT, "rag", "static", "index.html")

def patch(path, old, new, label):
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    if new in text:
        print(f"  [skip] {label} already patched.")
        return
    if old not in text:
        print(f"  [warn] {label}: original snippet not found, skipping.")
        return
    text = text.replace(old, new, 1)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"  [ok]   {label} patched.")

# 1) Server: include fetched text in JSON response
patch(SERVER,
      '_json_response(self, {"ok": True, "title": title, "label": label})',
      '_json_response(self, {"ok": True, "title": title, "label": label,\n                                  "snippet": text[:2000]})',
      "agent_server.py wiki response")

patch(SERVER,
      '_json_response(self, {"ok": True, "city": official_name})',
      '_json_response(self, {"ok": True, "city": official_name, "overview": overview})',
      "agent_server.py weather response")

patch(SERVER,
      '_json_response(self, {"ok": True, "count": count})',
      '_json_response(self, {"ok": True, "count": count, "snippet": text[:3000]})',
      "agent_server.py news response")

# 2) Frontend: also fix the wiki endpoint (was /api/docs/add-wiki, real route is /api/wiki)
patch(INDEX, "/api/docs/add-wiki", "/api/wiki",
      "index.html wiki endpoint")

# 3) Frontend: replace the four fetch functions with versions that show output
OLD_JS = '''    // \u2500\u2500 Tools \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500
    async function fetchWiki() {
      const input = document.getElementById('wiki-input');
      const topic = input.value.trim();
      if (!topic) return;
      try {
        const data = await api('/api/wiki', { method: 'POST', body: JSON.stringify({ topic }) });
        // input.value = ''; // Removed input clearing
        showToast(`Wikipedia article "${data.title || topic}" added to context`);
      } catch (e) { }
    }

    async function fetchWeather() {
      const input = document.getElementById('weather-input');
      const city = input.value.trim();
      if (!city) return;
      try {
        const data = await api('/api/weather', { method: 'POST', body: JSON.stringify({ city }) });
        // input.value = ''; // Removed input clearing
        showToast(`Weather for ${data.city || city} added to context`);
      } catch (e) { }
    }

    async function fetchNews(endpoint) {
      const input = document.getElementById('news-input');
      const query = input.value.trim();
      if (!query && endpoint !== 'sources') return;
      try {
        const data = await api('/api/news', { method: 'POST', body: JSON.stringify({ query, endpoint }) });
        showToast(`${data.count || 0} news articles added to context`);
      } catch (e) { }
    }

    async function scrapeAndAdd() {
      const input = document.getElementById('scrape-input');
      const url = input.value.trim();
      if (!url) return;
      try {
        await api('/api/docs/add-url', { method: 'POST', body: JSON.stringify({ url }) });
        showToast('Page scraped and added to context');
      } catch (e) { }
    }'''

NEW_JS = '''    // \u2500\u2500 Tools \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500
    function showToolResult(title, body) {
      const panel = document.getElementById('tool-result');
      const head  = document.getElementById('tool-result-title');
      const bodyEl= document.getElementById('tool-result-body');
      if (!panel) return;
      head.textContent = title;
      bodyEl.textContent = body;
      panel.style.display = 'block';
      panel.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }

    async function fetchWiki() {
      const input = document.getElementById('wiki-input');
      const topic = input.value.trim();
      if (!topic) return;
      showToolResult('Wikipedia: ' + topic, 'Fetching\u2026');
      try {
        const data = await api('/api/wiki', { method: 'POST', body: JSON.stringify({ topic }) });
        showToolResult('Wikipedia: ' + (data.title || topic), data.snippet || '(no preview)');
        showToast(`Wikipedia article "${data.title || topic}" added to context`);
      } catch (e) {
        showToolResult('Wikipedia error', String(e.message || e));
      }
    }

    async function fetchWeather() {
      const input = document.getElementById('weather-input');
      const city = input.value.trim();
      if (!city) return;
      showToolResult('Weather: ' + city, 'Fetching\u2026');
      try {
        const data = await api('/api/weather', { method: 'POST', body: JSON.stringify({ city }) });
        showToolResult('Weather: ' + (data.city || city), data.overview || '(no data)');
        showToast(`Weather for ${data.city || city} added to context`);
      } catch (e) {
        showToolResult('Weather error', String(e.message || e));
      }
    }

    async function fetchNews(endpoint) {
      const input = document.getElementById('news-input');
      const query = input.value.trim();
      if (!query && endpoint !== 'sources') return;
      showToolResult('News: ' + (query || endpoint), 'Fetching\u2026');
      try {
        const data = await api('/api/news', { method: 'POST', body: JSON.stringify({ query, endpoint }) });
        showToolResult(`News: ${query || endpoint} (${data.count || 0} articles)`,
                       data.snippet || '(no articles)');
        showToast(`${data.count || 0} news articles added to context`);
      } catch (e) {
        showToolResult('News error', String(e.message || e));
      }
    }

    async function scrapeAndAdd() {
      const input = document.getElementById('scrape-input');
      const url = input.value.trim();
      if (!url) return;
      showToolResult('Scraping: ' + url, 'Fetching\u2026');
      try {
        await api('/api/docs/add-url', { method: 'POST', body: JSON.stringify({ url }) });
        showToolResult('Scraped: ' + url, 'Page added to your knowledge base. Ask the chat about it.');
        showToast('Page scraped and added to context');
      } catch (e) {
        showToolResult('Scrape error', String(e.message || e));
      }
    }'''

patch(INDEX, OLD_JS, NEW_JS, "index.html tool fetch functions")

# 4) Frontend: insert result display panel below the tools grid
OLD_HTML = '''            <div class="input-group">
              <input type="text" class="input" id="scrape-input" placeholder="https://example.com">
              <button class="btn btn-primary btn-sm" onclick="scrapeAndAdd()">Scrape</button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- \u2550\u2550\u2550 SETTINGS PAGE \u2550\u2550\u2550 -->'''

NEW_HTML = '''            <div class="input-group">
              <input type="text" class="input" id="scrape-input" placeholder="https://example.com">
              <button class="btn btn-primary btn-sm" onclick="scrapeAndAdd()">Scrape</button>
            </div>
          </div>
        </div>

        <!-- Tool Result Panel -->
        <div id="tool-result" class="card" style="display:none;margin-top:20px">
          <div class="card-header">
            <span class="card-title" id="tool-result-title">Result</span>
          </div>
          <pre id="tool-result-body" style="white-space:pre-wrap;word-wrap:break-word;font-family:inherit;font-size:14px;line-height:1.5;margin:0;max-height:400px;overflow-y:auto"></pre>
        </div>
      </div>
    </div>

    <!-- \u2550\u2550\u2550 SETTINGS PAGE \u2550\u2550\u2550 -->'''

patch(INDEX, OLD_HTML, NEW_HTML, "index.html tool result panel")

print("\nDone. Restart serve.py and hard-refresh the browser (Ctrl+F5).")
