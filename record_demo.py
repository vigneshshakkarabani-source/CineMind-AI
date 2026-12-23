"""Record a single isolated Chrome tab. No desktop capture."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from time import perf_counter
import subprocess
import imageio_ffmpeg
import requests

dest = Path('presentation/CineMind_AI_Demo.mp4')
dest.parent.mkdir(exist_ok=True)
assert requests.get('http://127.0.0.1:8000/health',timeout=5).json()['conversation_provider']=='rule_based'
ff = imageio_ffmpeg.get_ffmpeg_exe()
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome',headless=True)
    page = browser.new_page(viewport={'width':1440,'height':1000})
    page.set_default_timeout(16000)
    def card(n,title,body):
        page.set_content(f'<body style="background:#101428;color:#eff2ff;padding:130px;font:38px/1.6 Segoe UI"><b style="color:#62dcce">CINEMIND AI &nbsp; / &nbsp; {n}</b><h1 style="font-size:68px;line-height:1.15">{title}</h1>{body}</body>')
    def click(s):
        page.get_by_text(s,exact=True).first.click()
        page.wait_for_timeout(1100)
    def message(s):
        entry = page.locator("textarea").last
        entry.fill(s)
        entry.press('Enter')
        page.get_by_text(s,exact=True).first.wait_for()
        page.wait_for_timeout(1200)
    video = subprocess.Popen([ff,'-loglevel','error','-y','-f','image2pipe','-vcodec','mjpeg','-r','5','-i','-',
        '-vcodec','libx264','-threads','2','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',str(dest.with_suffix('.tmp.mp4'))],stdin=subprocess.PIPE)
    frame = 0
    def hold(t):
        global frame
        print('Recording to',t,flush=True)
        while frame<t*5:
            img = page.screenshot(type='jpeg',quality=88)
            video.stdin.write(img)
            frame+=1
            page.wait_for_timeout(75)
    try:
        card('01   DISCOVERY','What should I watch tonight?','A list of popular films can ignore your mood. A search box expects you to know a title already.')
        hold(15)
        card('01   DISCOVERY','Start with a film you liked.','CineMind remembers preferences, filters a local catalog and explains how a suggestion fits.')
        hold(30)
        card('02   DATA','610 viewers · 9,742 titles','MovieLens contains 100,836 ratings. About 98.3% of viewer and title pairs have no rating. Unknown preferences stay unknown.')
        hold(45)
        card('02   METHOD','Predict the next positive rating','Keep equal times together. Fit on 81,493 ratings, select on 9,568 and refit on 91,061. Rank unseen films against 9,775 later ratings. Four stars count as positive.')
        hold(60)
        card('02   RESULTS','Popularity led on both splits','Test NDCG@10 across 562 viewers<br>Popularity &nbsp; 0.049435<br>Factors and hybrid &nbsp; 0.041844<br>Genre cosine &nbsp; 0.006324')
        hold(75)
        page.goto('http://127.0.0.1:8501')
        page.get_by_text('Get Recommendations',exact=True).first.wait_for()
        hold(81)
        click('Reset session')
        click('AI Movie Assistant')
        hold(87)
        for t,s in [(99,'I liked Shutter Island.'),(111,'Only movies from 2000 onward.'),(123,'Skip horror.')]:
            message(s)
            hold(t)
        def focus(s):
            page.get_by_text(s,exact=True).first.evaluate("e=>e.scrollIntoView({block:'center'})")
        focus('No Horror')
        hold(130)
        focus('Seen')
        hold(134)
        click('Seen')
        focus('Why?')
        hold(143)
        click('Why?')
        focus('No Horror')
        hold(153)
        message('Remove the Horror restriction.')
        focus('From 2000')
        page.get_by_text('No Horror',exact=True).first.wait_for(state='hidden')
        hold(165)
        page.goto('about:blank')
        card('04   NEXT STEPS','A starting point for discovery','The catalog ends in 2018. New viewers can supply favorites. Better metadata and real viewer studies could test whether these lists help people choose.')
        hold(180)
    finally:
        video.stdin.close()
        assert video.wait()==0
        browser.close()
    assert frame==900
    dest.with_suffix('.tmp.mp4').replace(dest)
    subprocess.run([ff,'-v','error','-xerror','-i',str(dest),'-f','null','-'],check=True)

