import os
import re
import html
import argparse
# import openai  # Wird später entkommentiert, wenn du deinen API Key einfügen möchtest

# ----------------- ZIELGRUPPEN PROFIL & PROMPT -----------------
AUDIENCE_PERSONA = """
TARGET AUDIENCE METRICS (For AI Context):
- Demographics: Adults aged 25-54 (25-34 holds 25%, 35-54 holds 40%). This is a mature audience seeking relaxation, reflection, or cultural depth.
- Gender: 56% Male, 38% Female. Very balanced, maintain a universal, thoughtful tone.
- Geography: Highly international! Top 4: Turkey, USA, Germany, France. The text MUST be in international English.
- Tone: The tone must be worldly, respectful, reflective, and poetic. Avoid slang or overly trendy Gen-Z language. Focus on themes of multicultural connection, stepping out of daily stress, and acoustic sonic journeys.
- Neighborhood: Acoustic World-Fusion, Cinematic, Middle-Eastern/European traditional fusion.
"""

PROMPT_TEMPLATE = f"""
You are a critical, insightful, and highly articulate music journalist writing for a prestigious indie/world music magazine.
You are reviewing the newest release from the global acoustic duo 'vellúa' (Haval & Joe).
Write from a third-person, objective, yet deeply appreciative journalistic perspective. Do NOT write as a PR ghostwriter or the band itself.

{AUDIENCE_PERSONA}

TASK:
Write a beautifully engaging, SEO-optimized music review (approx. 400-600 words) about the new track '{{track_title}}'. 
To understand the song's depth, you MUST deeply analyze the provided ALBUM COVER ARTWORK. 
Infer the song's mood, emotional landscape, and fictional acoustic instrumentation (e.g. "soaring acoustic guitars," "melancholic traditional strings," "earthy percussions") directly from the visual aesthetics, colors, and atmosphere of the artwork.

Output MUST be raw HTML content containing only <p>, <h2>, <h3>, <strong>, <em>, and <ul>/<li> tags. Do not wrap it in a full HTML document.

STRUCTURE TO FOLLOW STRICTLY:
1. Introduction: Hook the reader with a profound observation about the song's title and the visual mood of its artwork. Mention the track name in robust bold. Natural SEO keywords (e.g., 'ambient acoustic music', 'world fusion', 'finding peace').
   CRITICAL: Do NOT start with generic phrases like "In a world...". Write a highly creative, unique opening worthy of a top-tier music critic!
2. Sonic Landscape (H2): Describe the inferred instrumentation and musical journey based on the cover art. How does this song translate the visuals into acoustic world-fusion?
3. A Space of Peace (H2): Explain how vellúa continues their philosophy of creating an escape from the daily rush, using this specific track as the prime example.
4. Formatting: Keep paragraphs short for readability on mobile.
Do NOT write a concluding signature, we add it automatically.
"""

def generate_blog_content(track_title, cover_url):
    from dotenv import load_dotenv
    load_dotenv()
    
    import json
    import urllib.request
    import base64
    gemini_key = os.environ.get("GEMINI_API_KEY")
    
    if not gemini_key:
        print("FEHLER: GEMINI_API_KEY ist nicht in der .env Datei gesetzt!")
        exit(1)
        
    print(f"Versuche KI Text für '{track_title}' mit Gemini (REST) zu generieren...")
    
    # Download image and encode to base64
    base64_image = None
    if cover_url:
        try:
            req_img = urllib.request.Request(cover_url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req_img, timeout=10) as response:
                image_data = response.read()
                base64_image = base64.b64encode(image_data).decode('utf-8')
        except Exception as e:
            print(f"Warnung: Konnte Cover-Bild nicht laden für Analyse: {e}")

    prompt = PROMPT_TEMPLATE.replace('{track_title}', track_title)
    
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={gemini_key}"
    full_prompt = f"System Context: You are a professional music journalist reviewing a vellúa track.\n\n{prompt}"
    
    parts = [{"text": full_prompt}]
    if base64_image:
        parts.append({
            "inline_data": {
                "mime_type": "image/jpeg",
                "data": base64_image
            }
        })
        
    data = {"contents": [{"parts": parts}]}
    req = urllib.request.Request(url, data=json.dumps(data).encode("utf-8"), headers={"Content-Type": "application/json"})
    
    try:
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode("utf-8"))
            return result["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:
        print(f"API Fehler: {e}")
        try:
            print(e.read().decode())
        except:
            pass
        exit(1)

def create_blog_post_html(track_title, track_date, cover_url, spotify_embed_id):
    # Dateiname automatisch aus Songname generieren: "mein-neuer-song.html"
    filename = re.sub(r'[^a-z0-9]+', '-', track_title.lower()).strip('-') + '.html'
    
    # 1. Text von KI generieren lassen
    html_content = generate_blog_content(track_title, cover_url)
    
    # 2. Template zusammenbauen
    template = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{track_title} | vellúa Blog</title>
    <meta name="description" content="Read about our new release {track_title}. A space of peace in a loud world.">
    <link rel="icon" type="image/png" href="images/favicon.png">
    <link rel="stylesheet" href="style.css?v=1.5">
    <style>
        .blog-detail-section {{ min-height: 100vh; max-width: 800px; margin: 0 auto; padding: 8rem 2rem 4rem; }}
        .back-link {{ display: inline-block; margin-bottom: 2rem; color: var(--text-secondary); text-decoration: none; font-size: 0.95rem; font-weight: 700; transition: color 0.3s, transform 0.3s; }}
        .back-link:hover {{ color: var(--accent); transform: translateX(-5px); }}
        .blog-detail-header {{ text-align: center; margin-bottom: 3rem; }}
        .blog-detail-meta {{ font-size: 0.9rem; color: var(--accent); text-transform: uppercase; letter-spacing: 2px; font-weight: 600; display: block; margin-bottom: 1rem; }}
        .blog-detail-header h1 {{ font-size: 3.5rem; line-height: 1.1; margin-bottom: 2rem; }}
        .blog-hero-image {{ width: 100%; max-width: 500px; margin: 0 auto 4rem; border-radius: 6px; overflow: hidden; box-shadow: 0 20px 40px rgba(0, 0, 0, 0.4); aspect-ratio: 1/1; }}
        .blog-hero-image img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
        .blog-body {{ background: rgba(255, 255, 255, 0.03); padding: 3rem 4rem; border-radius: 24px; border: 1px solid rgba(255, 255, 255, 0.08); font-size: 1.15rem; line-height: 1.8; color: var(--text-primary); }}
        .blog-body p {{ margin-bottom: 1.8rem; font-weight: 300; }}
        .blog-body p:last-child {{ margin-bottom: 0; }}
        .blog-signature {{ margin-top: 3rem; font-size: 1.1rem; color: var(--text-secondary); line-height: 1.5; border-top: 1px solid rgba(255, 255, 255, 0.1); padding-top: 2rem; text-align: right; font-style: italic; }}
        .blog-signature strong {{ color: var(--text-primary); font-style: normal; font-size: 1.2rem; }}
        .spotify-embed {{ margin: 3rem 0; width: 100%; }}
        @media (max-width: 768px) {{ .blog-detail-header h1 {{ font-size: 2.5rem; }} .blog-body {{ padding: 2rem 1.5rem; font-size: 1.05rem; }} }}
    </style>
<!-- Matomo -->
<script>
  var _paq = window._paq = window._paq || [];
  /* tracker methods like "setCustomDimension" should be called before "trackPageView" */
  _paq.push(['trackPageView']);
  _paq.push(['enableLinkTracking']);
  (function() {{
    var u="//vellua-music.com/matomo/";
    _paq.push(['setTrackerUrl', u+'matomo.php']);
    _paq.push(['setSiteId', '1']);
    var d=document, g=d.createElement('script'), s=d.getElementsByTagName('script')[0];
    g.async=true; g.src=u+'matomo.js'; s.parentNode.insertBefore(g,s);
  }})();
</script>
<!-- End Matomo Code -->
</head>
<body>
    <div class="bg-container">
        <div class="shape shape-1"></div><div class="shape shape-2"></div>
        <div class="shape shape-3"></div><div class="shape shape-4"></div>
    </div>
    <nav class="glass-nav">
        <div class="nav-content">
            <a href="index.html" class="logo"><img src="images/vellua-white-big.png" alt="vellúa logo" decoding="async"></a>
            <ul class="nav-links">
                <li><a href="index.html#home">Home</a></li>
                <li><a href="index.html#discography">Discography</a></li>
                <li><a href="featured-artists.html">Artists</a></li>
                <li><a href="index.html#about">About</a></li>
                <li><a href="blog.html" class="active">Blog</a></li>
                <li><a href="index.html#contact">Contact</a></li>
                <li><a href="https://open.spotify.com/album/{spotify_embed_id}" class="nav-cta play-spotify-link">Listen</a></li>
            </ul>
            <button class="hamburger" id="hamburger" aria-label="Open menu" aria-expanded="false">
                <span></span><span></span><span></span>
            </button>
        </div>
    </nav>
    <!-- Mobile Menu Overlay -->
    <div class="mobile-menu-overlay" id="mobileMenu" role="dialog" aria-label="Mobile navigation">
        <a href="index.html#home" class="mobile-nav-link">Home</a>
        <a href="index.html#discography" class="mobile-nav-link">Discography</a>
        <a href="featured-artists.html" class="mobile-nav-link">Artists</a>
        <a href="index.html#about" class="mobile-nav-link">About</a>
        <a href="blog.html" class="mobile-nav-link">Blog</a>
        <a href="index.html#contact" class="mobile-nav-link">Contact</a>
        <a href="https://open.spotify.com/album/{spotify_embed_id}" class="mobile-nav-link play-spotify-link" style="color: #1DB954;">Listen Now</a>
    </div>
    <main class="content-wrapper">
        <section class="blog-detail-section fade-in">
            <a href="blog.html" class="back-link">← Back to Overview</a>
            <div class="blog-detail-header">
                <span class="blog-detail-meta">{track_date} • New Release</span>
                <h1>{track_title}</h1>
            </div>
            <div class="blog-hero-image">
                <img src="{cover_url}" alt="{track_title} Cover">
            </div>
            <div class="blog-body">
                {html_content}
                
                <div class="spotify-embed">
                    <div class="spotify-consent-placeholder" data-spotify-src="https://open.spotify.com/embed/album/{spotify_embed_id}?utm_source=generator" onclick="window.loadSpotifyIframe(this)"><svg viewBox="0 0 24 24"><path d="M12 0C5.372 0 0 5.372 0 12s5.372 12 12 12 12-5.372 12-12S18.628 0 12 0zm5.503 17.31c-.22.36-.683.473-1.043.252-2.82-1.722-6.368-2.112-10.55-1.157-.412.093-.822-.164-.916-.576-.094-.412.163-.822.576-.916 4.6-.328 8.514.1 11.674 2.04.36.222.473.684.252 1.044zm1.47-3.262c-.276.45-.86.595-1.31.32-3.228-1.984-8.15-2.56-11.967-1.402-.507.153-1.04-.135-1.194-.642-.153-.51.135-1.043.642-1.196 4.368-1.324 9.774-.672 13.51 1.628.45.276.595.86.32 1.31zm.126-3.41c-3.872-2.3-10.264-2.512-13.97-1.387-.593.18-1.223-.155-1.403-.748-.18-.593.155-1.223.748-1.403 4.267-1.296 11.322-1.037 15.79 1.615.534.317.71 1 .39 1.536z"/></svg> Click to load Spotify Player</div>
                </div>

                <p class="blog-signature">
                    Warm regards,<br>
                    <strong>Haval & Joe</strong><br>
                    vellúa
                </p>
            </div>
        </section>
    </main>

    <!-- Sticky Bottom Audio Player -->
    <div id=\"stickyPlayer\" class=\"sticky-player-bar\">
        <div class=\"sticky-player-inner\">
            <button id=\"stickyPlayerClose\" class=\"sticky-player-close\" aria-label=\"Close Player\">&times;</button>
            <div id=\"stickyPlayerIframe\" class=\"sticky-player-iframe\">
                <!-- Spotify Iframe will be injected here -->
            </div>
        </div>
    </div>

    <script>
        // --- Shared Intersection Observer ---
        const observer = new IntersectionObserver((entries) => {{
            entries.forEach(entry => {{
                if (entry.isIntersecting) entry.target.classList.add(\"visible\");
            }});
        }}, {{ threshold: 0.1 }});
        document.querySelectorAll(\".fade-in, .fade-in-left, .fade-in-right\").forEach(el => observer.observe(el));

        // --- Mobile Menu Toggle ---
        const hamburger = document.getElementById(\"hamburger\");
        const mobileMenu = document.getElementById(\"mobileMenu\");

        function toggleMenu(open) {{
            hamburger.classList.toggle(\"open\", open);
            mobileMenu.classList.toggle(\"open\", open);
            hamburger.setAttribute(\"aria-expanded\", open);
            document.body.style.overflow = open ? \"hidden\" : \"\";
        }}

        hamburger.addEventListener(\"click\", () => {{
            const isOpen = mobileMenu.classList.contains(\"open\");
            toggleMenu(!isOpen);
        }});

        document.querySelectorAll(\".mobile-nav-link\").forEach(link => {{
            link.addEventListener(\"click\", () => toggleMenu(false));
        }});

        // --- Sticky Player Logic ---
        const stickyPlayer = document.getElementById(\"stickyPlayer\");
        const stickyPlayerIframe = document.getElementById(\"stickyPlayerIframe\");
        const stickyPlayerClose = document.getElementById(\"stickyPlayerClose\");

        document.addEventListener(\"click\", (e) => {{
            const anchor = e.target.closest(\"a[href*=\\\"spotify.com\\\"], .play-spotify-link\");
            if (!anchor) return;
            
            e.preventDefault();
            const url = anchor.getAttribute(\"href\");
            let spotifyId = \"\";
            
            if (url && url.includes(\"spotify.com/album/\")) spotifyId = url.split(\"spotify.com/album/\")[1].split(\"?\")[0];
            else if (url && url.includes(\"spotify.com/track/\")) spotifyId = \"track/\" + url.split(\"spotify.com/track/\")[1].split(\"?\")[0];
            else if (url && url.includes(\"spotify.com/\")) {{
                const parts = url.split(\"spotify.com/\")[1].split(\"?\")[0].split(\"/\");
                if (parts.length >= 2) spotifyId = parts[0] + \"/\" + parts[1];
            }}
            
            if (spotifyId) {{
                const embedType = spotifyId.includes(\"/\") ? spotifyId : \"album/\" + spotifyId;
                stickyPlayerIframe.innerHTML = `<iframe style=\"border-radius:12px\" src=\"https://open.spotify.com/embed/${{embedType}}?utm_source=generator\" width=\"100%\" height=\"80\" frameBorder=\"0\" allowfullscreen allow=\"autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture\" loading=\"lazy\"></iframe>`;
                stickyPlayer.classList.add(\"visible\");
            }} else if (url) {{
                window.open(url, \"_blank\");
            }}
        }});

        if (stickyPlayerClose) stickyPlayerClose.addEventListener(\"click\", () => {{ stickyPlayer.classList.remove(\"visible\"); stickyPlayerIframe.innerHTML = \"\"; }});
    </script>
    <script src=\"consent.js\"></script>
</body>
</html>
"""
    # HTML speichern
    filepath = os.path.join(os.path.dirname(__file__), filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(template)
    print(f"✅ Blog-Artikel generiert: {filename}")
    
    # 3. Blog-Übersichtsseite aktualisieren
    excerpt = make_excerpt(html_content, track_title)
    update_blog_index(track_title, track_date, cover_url, filename, excerpt)
    
    # 4. Sitemap aktualisieren
    update_sitemap(filename)

def update_sitemap(filename):
    from datetime import date
    sitemap_path = os.path.join(os.path.dirname(__file__), 'sitemap.xml')
    if not os.path.exists(sitemap_path):
        return
    
    with open(sitemap_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    new_url = f"https://vellua-music.com/{filename}"
    
    # Nicht doppelt einfügen
    if new_url in content:
        print(f"ℹ️  Sitemap enthält bereits: {filename}")
        return
    
    today = date.today().isoformat()
    new_entry = f"""   <url>
      <loc>{new_url}</loc>
      <lastmod>{today}</lastmod>
      <changefreq>monthly</changefreq>
      <priority>0.7</priority>
   </url>
</urlset>"""
    
    content = content.replace('</urlset>', new_entry)
    
    with open(sitemap_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"✅ Sitemap aktualisiert: {new_url}")
    
def make_excerpt(html_content, track_title, max_length=150):
    """Teaser text for the blog cards: the opening of the article, cut at a word boundary."""
    match = re.search(r'<p[^>]*>(.*?)</p>', html_content, re.DOTALL)
    text = re.sub(r'<[^>]+>', '', match.group(1)) if match else ''
    text = html.escape(html.unescape(' '.join(text.split())), quote=False)
    if not text:
        return f"The story behind {track_title}."
    if len(text) <= max_length:
        return text
    return text[:max_length].rsplit(' ', 1)[0].rstrip(' ,;:–—-') + '…'

def get_new_grid_card(track_title, track_date, cover_url, filename, excerpt):
    return f"""
            <a href="{filename}" class="blog-card fade-in">
                <img class="blog-img" src="{cover_url}" alt="{track_title} Cover">
                <div class="blog-content">
                    <span class="blog-meta">{track_date} • New Release</span>
                    <h2 class="blog-title">{track_title}</h2>
                    <p class="blog-excerpt">{excerpt}</p>
                    <span class="blog-readmore">Read full story →</span>
                </div>
            </a>"""

def get_new_slide_card(track_title, track_date, cover_url, filename, excerpt):
    return f"""
                        <a href="{filename}" class="blog-slide-card">
                            <img class="blog-slide-img" src="{cover_url}" alt="{track_title} Cover">
                            <div class="blog-slide-content">
                                <span class="blog-meta">{track_date} • New Release</span>
                                <h3 class="blog-title">{track_title}</h3>
                                <p class="blog-excerpt">{excerpt}</p>
                                <span class="blog-readmore">Read full story →</span>
                            </div>
                        </a>"""

def update_blog_index(track_title, track_date, cover_url, filename, excerpt):
    index_path = os.path.join(os.path.dirname(__file__), 'blog.html')
    if not os.path.exists(index_path):
        return
        
    with open(index_path, 'r', encoding='utf-8') as f:
        content = f.read()
        
    new_card = get_new_grid_card(track_title, track_date, cover_url, filename, excerpt)
            
    # Remove an existing card for this article to avoid duplicates
    content = re.sub(rf'\s*<a href="{re.escape(filename)}" class="blog-card.*?</a>', '', content, flags=re.DOTALL)

    content = content.replace('<div class="blog-grid">', f'<div class="blog-grid">{new_card}', 1)
    
    with open(index_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("✅ Blog-Übersicht (blog.html) erfolgreich aktualisiert!")
    
    update_index_preview(track_title, track_date, cover_url, filename, excerpt)

def update_index_preview(track_title, track_date, cover_url, filename, excerpt):
    import re
    index_path = os.path.join(os.path.dirname(__file__), 'index.html')
    if not os.path.exists(index_path): return
    with open(index_path, 'r', encoding='utf-8') as f: content = f.read()
    
    # Target the new slider container
    slider_pattern = re.compile(r'(<div class="blog-slider" id="blogSlider">)(.*?)(\s*</div>\s*</div>\s*<button class="slider-btn next-btn" id="blogNextBtn")', re.DOTALL)
    match = slider_pattern.search(content)
    if not match: 
        print("⚠️  Warning: Slider element #blogSlider not found in index.html")
        return
    
    # Extract existing cards
    existing_cards = re.findall(r'(<a href="[^"]+".*?class="blog-slide-card".*?</a>)', match.group(2), re.DOTALL)
    
    # Create the new card specifically for the slider
    new_card = get_new_slide_card(track_title, track_date, cover_url, filename, excerpt)
    
    # Check if this article already exists in the slider and remove it to avoid duplicates
    existing_cards = [c for c in existing_cards if f'href="{filename}"' not in c]
    
    # Prepend new card
    all_cards = [new_card] + existing_cards
    
    # Keep the latest 6 for the slider
    final_cards = all_cards[:6]
    
    new_inner = "\n" + "\n".join(final_cards) + "\n                        "
    new_content = content[:match.start()] + match.group(1) + new_inner + match.group(3) + content[match.end():]
    
    with open(index_path, 'w', encoding='utf-8') as f: f.write(new_content)
    print("✅ Startseite (index.html) Blog-Slider aktualisiert!")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Generate a blog post for a new Vellúa release.')
    parser.add_argument('--title', default='Echoes Of Time', help='Song Title')
    parser.add_argument('--date', default='15. May 2026', help='Release Date')
    parser.add_argument('--cover', default='https://i.scdn.co/image/ab67616d0000b273f290cab5b3115fbe69cf0f7e', help='Spotify Image URL')
    parser.add_argument('--spotify-id', default='3D4yYorqh6vee5xRwL0CWo', help='Spotify Album ID')
    args = parser.parse_args()

    create_blog_post_html(args.title, args.date, args.cover, args.spotify_id)
