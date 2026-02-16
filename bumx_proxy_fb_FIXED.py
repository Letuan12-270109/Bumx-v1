import requests, os, re, json, base64, random, uuid, sys, time, platform 
from time import sleep
from datetime import datetime 
from colorama import Fore, Style, init
init(autoreset=True)


# ================== LOGO (MERGED FROM logo.py) ==================
RESET = "\033[0m"
BOLD  = "\033[1m"

C1 = "\033[38;5;51m"
C2 = "\033[38;5;75m"
C3 = "\033[38;5;99m"
C4 = "\033[38;5;129m"
C5 = "\033[38;5;196m"

def banner():
    logo = f"""{BOLD}
{C1}████████╗██╗      ████████╗ ██████╗  ██████╗ ██╗
{C2}╚══██╔══╝██║      ╚══██╔══╝██╔═══██╗██╔═══██╗██║
{C3}   ██║   ██║         ██║   ██║   ██║██║   ██║██║
{C4}   ██║   ██║         ██║   ██║   ██║██║   ██║██║
{C5}   ██║   ███████╗    ██║   ╚██████╔╝╚██████╔╝███████╗
{C5}   ╚═╝   ╚══════╝    ╚═╝    ╚═════╝  ╚═════╝ ╚══════╝
{RESET}
"""
    print(logo)
# ================================================================


# ================== GLOBAL VARIABLES ==================
proxy_list = []
proxy_rotator = None

# ================== PROXY MANAGEMENT ==================
class ProxyRotator:
    def __init__(self, proxies: list[str]):
        self.proxies = proxies[:] if proxies else []
        self.i = 0

    def has_proxy(self):
        return bool(self.proxies)

    def current(self) -> str | None:
        if not self.proxies:
            return None
        return self.proxies[self.i % len(self.proxies)]

    def rotate(self) -> str | None:
        if not self.proxies:
            return None
        self.i = (self.i + 1) % len(self.proxies)
        return self.current()

def to_requests_proxies(proxy_str: str | None) -> dict | None:
    if not proxy_str:
        return None
    p = proxy_str.strip().split(':')
    # Hỗ trợ cả 2 dạng: user:pass:host:port hoặc host:port:user:pass
    if len(p) == 4:
        try:
            host, port, user, past = p
            int(port)
        except ValueError:
            user, past, host, port = p
        return {
            'http':  f'http://{user}:{past}@{host}:{port}',
            'https': f'http://{user}:{past}@{host}:{port}',
        }
    # Dạng host:port
    if len(p) == 2:
        host, port = p
        return {
            'http':  f'http://{host}:{port}',
            'https': f'http://{host}:{port}',
        }
    return None

def check_proxy_fast(proxy_str: str) -> bool:
    # Đơn giản: gọi 1 URL nhẹ với timeout ngắn
    try:
        _sess = requests.Session()
        r = _sess.get(
            'http://www.google.com/generate_204',
            proxies=to_requests_proxies(proxy_str),
            timeout=6
        )
        return r.status_code in (204, 200)
    except Exception:
        return False

def get_proxy_info(proxy_str: str) -> str:
    """Lấy thông tin IP public của proxy"""
    try:
        _sess = requests.Session()
        r = _sess.get(
            'https://api64.ipify.org',
            proxies=to_requests_proxies(proxy_str),
            timeout=10
        )
        if r.status_code == 200:
            return r.text.strip()
    except:
        try:
            _sess = requests.Session()
            r = _sess.get(
                'http://api.ipify.org',
                proxies=to_requests_proxies(proxy_str),
                timeout=10
            )
            if r.status_code == 200:
                return r.text.strip()
        except:
            pass
    return "Unknown"

def check_proxy(proxy):
    session = requests.Session()
    response = session.post('https://kiemtraip.vn/check-proxy',data={'option': 'checkCountry', 'changeTimeout': '5000', 'changeUrl': 'http://www.google.com', 'proxies': str(proxy)}).text
    if '<span class="text-success copy">' in response:
        ip = response.split('<span class="text-success copy">')[1].split()[0].split('</span>')[0]
        return {'status': "success", 'ip': ip}
    else:
        return {'status': "error", 'ip': None}

def add_proxy():
    i = 1
    proxy_list = []
    prints(255,255,0,f"Nhập Proxy Theo Dạng: username:password:host:port hoặc host:port:username:password")
    prints(255,255,0,f"Nhấn Enter để bỏ qua và tiếp tục không dùng proxy.")
    while True:
        proxy = input(f'Nhập Proxy Số {i}: ').strip()
        if proxy == '':
            if i == 1:
                return []
            break
        try:
            check = check_proxy(proxy)
            if check['status'] == "success":
                i += 1
                prints(0,255,0,f'Proxy Hoạt Động: {check["ip"]}')
                proxy_list.append(proxy)
            else:
                prints(255,0,0,f'Proxy Die! Vui Lòng Nhập Lại !!!')
        except Exception as e:
            prints(255,0,0,f'Lỗi Kiểm Tra Proxy: {str(e)}')
    return proxy_list
def clear_screen():
    os.system('cls' if platform.system() == "Windows" else 'clear')
def decode_base64(encoded_str):
    decoded_bytes = base64.b64decode(encoded_str)
    decoded_str = decoded_bytes.decode('utf-8')
    return decoded_str

def encode_to_base64(_data):
    byte_representation = _data.encode('utf-8')
    base64_bytes = base64.b64encode(byte_representation)
    base64_string = base64_bytes.decode('utf-8')
    return base64_string
def prints(*args, **kwargs):
    # màu mặc định: trắng
    r, g, b = 255, 255, 255
    text = "text"
    end = "\n"

    # xử lý truyền tham số
    if len(args) == 1:
        text = args[0]
    elif len(args) >= 3:
        r, g, b = args[0], args[1], args[2]
        if len(args) >= 4:
            text = args[3]
    if "text" in kwargs:
        text = kwargs["text"]
    if "end" in kwargs:
        end = kwargs["end"]

    print(f"\033[38;2;{r};{g};{b}m{text}\033[0m", end=end)
def facebook_info(cookie: str, proxy: str = None, timeout: int = 10):
    try:
        session = requests.Session()
        
        # Thiết lập proxy nếu có
        if proxy:
            session.proxies = to_requests_proxies(proxy)
        
        session_id = str(uuid.uuid4())  # tạo session_id ngẫu nhiên
        fb_dtsg = ""
        jazoest = ""
        lsd = ""
        name = ""
        user_id = cookie.split("c_user=")[1].split(";")[0]

        headers = {
            "authority": "www.facebook.com",
            "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9",
            "accept-language": "vi",
            "sec-ch-prefers-color-scheme": "light",
            "sec-ch-ua": '"Chromium";v="106", "Google Chrome";v="106", "Not;A=Brand";v="99"',
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": '"Windows"',
            "sec-fetch-dest": "document",
            "sec-fetch-mode": "navigate",
            "sec-fetch-site": "none",
            "sec-fetch-user": "?1",
            "upgrade-insecure-requests": "1",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                          "AppleWebKit/537.36 (KHTML, like Gecko) "
                          "Chrome/106.0.0.0 Safari/537.36",
            "viewport-width": "1366",
            "Cookie": cookie
        }

        # Lấy fb_dtsg, jazoest, lsd
        url = session.get(f"https://www.facebook.com/{user_id}", headers=headers, timeout=timeout).url
        response = session.get(url, headers=headers, timeout=timeout).text

        fb_token = re.findall(r'\["DTSGInitialData",\[\],\{"token":"(.*?)"\}', response)
        if fb_token:
            fb_dtsg = fb_token[0]

        jazo = re.findall(r'jazoest=(.*?)\"', response)
        if jazo:
            jazoest = jazo[0]

        lsd_match = re.findall(r'"LSD",\[\],\{"token":"(.*?)"\}', response)
        if lsd_match:
            lsd = lsd_match[0]

        # Lấy thông tin user
        get = session.get("https://www.facebook.com/me", headers=headers, timeout=timeout).url
        url = "https://www.facebook.com/" + get.split("%2F")[-2] + "/" if "next=" in get else get
        response = session.get(url, headers=headers, params={"locale": "vi_VN"}, timeout=timeout)

        data_split = response.text.split('"CurrentUserInitialData",[],{')
        json_data_raw = "{" + data_split[1].split("},")[0] + "}"
        parsed_data = json.loads(json_data_raw)

        user_id = parsed_data.get("USER_ID", "0")
        name = parsed_data.get("NAME", "")

        # Check lỗi đặc biệt
        if user_id == "0" and name == "":
            print("[!] Cookie out.")
            sys.exit(0)
        elif "828281030927956" in response.text:
            print("[!] Acc bị checkpoint 956.")
            sys.exit(0)
        elif "1501092823525282" in response.text:
            print("[!] Acc bị checkpoint 282.")
            sys.exit(0)
        elif "601051028565049" in response.text:
            print("[!] Acc bị spam.")
            sys.exit(0)

        # Nếu ok thì return json_data
        json_data = {
            'success': True,
            'user_id': user_id,
            'fb_dtsg': fb_dtsg,
            'jazoest': jazoest,
            'lsd': lsd,
            'name': name,
            'session': session,
            'session_id': session_id,
            'cookie': cookie,
            'headers': headers
        }
        return json_data

    except Exception as e:
        print(f"[Facebook.info] Error: {e}")
        sys.exit(0)
def get_data_fb(cookie, proxy=None):
    prints(255,255,0,f'Đang lấy thông tin tài khoản FB',end='\r')
    headers = {
        'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'accept-language': 'en-US,en;q=0.9,vi;q=0.8',
        'cache-control': 'max-age=0',
        'dpr': '1',
        'priority': 'u=0, i',
        'sec-ch-prefers-color-scheme': 'light',
        'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"',
        'sec-ch-ua-full-version-list': '"Chromium";v="140.0.7339.208", "Not=A?Brand";v="24.0.0.0", "Google Chrome";v="140.0.7339.208"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-model': '""',
        'sec-ch-ua-platform': '"Windows"',
        'sec-ch-ua-platform-version': '"10.0.0"',
        'sec-fetch-dest': 'document',
        'sec-fetch-mode': 'navigate',
        'sec-fetch-site': 'same-origin',
        'sec-fetch-user': '?1',
        'upgrade-insecure-requests': '1',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36',
        'viewport-width': '811',
        'cookie': cookie,
    }
    try:
        user_id=cookie.split('c_user=')[1].split(';')[0]
        proxies = to_requests_proxies(proxy) if proxy else None
        response = requests.get('https://www.facebook.com/',headers=headers, proxies=proxies).text
        fb_dtsg=re.findall('{"dtsg":{"token":".*?"',response)[0].split('":"')[1].split('"')[0]
        jazoest=re.findall('&jazoest=.*?"',response)[0].split('=')[1].split('"')[0]
        lsd=re.findall('"LSD".*?"}',response)[0].split('":"')[1].split('"}')[0]
        name=re.findall('"NAME":".*?"',response)[0].split('":"')[1].split('"')[0].encode('latin1').decode('unicode_escape')
        session_id=re.findall('sessionID":".*?"',response)[0].split('":"')[1].split('"')[0]
        json_data={
            'success':True,
            'user_id':user_id,
            'fb_dtsg':fb_dtsg,
            'jazoest':jazoest,
            'lsd':lsd,
            'name':name,
            'session':requests.Session(),
            'session_id':session_id,
            'cookie':cookie,
            'headers':headers
        }
        return json_data
    except Exception as e:
        prints(Fore.RED+f'Lỗi khi lấy thông tin tài khoản: {e}')
        return {'success':False}

def get_post_id(session,cookie,link):
    prints(255,255,0,f'Đang lấy post id',end='\r')
    headers = {
        'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'accept-language': 'en-US,en;q=0.9,vi;q=0.8',
        'dpr': '1',
        'priority': 'u=0, i',
        'sec-ch-prefers-color-scheme': 'light',
        'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"',
        'sec-ch-ua-full-version-list': '"Chromium";v="140.0.7339.208", "Not=A?Brand";v="24.0.0.0", "Google Chrome";v="140.0.7339.208"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-model': '""',
        'sec-ch-ua-platform': '"Windows"',
        'sec-ch-ua-platform-version': '"10.0.0"',
        'sec-fetch-dest': 'document',
        'sec-fetch-mode': 'navigate',
        'sec-fetch-site': 'none',
        'sec-fetch-user': '?1',
        'upgrade-insecure-requests': '1',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36',
        'viewport-width': '811',
        'cookie': cookie,
    }
    try:
        response = session.get(link, headers=headers).text
        response= re.sub(r"\\", "", response)
        # print(Fore.GREEN+f'{response}')
        # with open('text.txt','w+',encoding='utf-8') as f:
        #   f.write(response)
        page_id=''
        post_id=''
        stories_id=''
        permalink_id=''
        try:
            if '"post_id":"' in str(response):
                permalink_id=re.findall('"post_id":".*?"',response)[0].split(':"')[1].split('"')[0]
                prints(255,255,0,f'permalink_id là: {permalink_id[:20]}      ',end='\r')
        except:
            pass
        try:
            if 'posts' in str(response):
                post_id=response.split('posts')[1].split('"')[0]
                post_id=post_id.replace("/", "")
                post_id = re.sub(r"\\", "", post_id)
                prints(255,255,0,f'Post id là: {post_id[:20]}       ',end='\r')
        except:
            pass
        try:
            if 'storiesTrayType' in response and not '"profile_type_name_for_content":"PAGE"' in response:
                stories_id=re.findall('"card_id":".*?"',response)[0].split('":"')[1].split('"')[0]
                prints(255,255,0,f'stories_id là: {stories_id[:20]}      ',end='\r')
        except:
            pass
        try:
            if '"page_id"' in response:
                page_id=re.findall('"page_id":".*?"',response)[0].split('id":"')[1].split('"')[0]
                prints(255,255,0,f'page_id là: {page_id[:20]}        ',end='\r')
        except:
            pass
        return {'success':True,'post_id':post_id,'permalink_id':permalink_id,'stories_id':stories_id,'page_id':page_id}
    except Exception as e:
        print(Fore.RED+f'Lỗi khi lấy ID post: {e}')
        return {'success':False}



def react_post_perm(data,object_id,type_react, proxy=None):
    prints(255,255,0,f'Đang thả {type_react} vào {object_id[:20]}       ',end='\r')

    headers = {
        'accept': '*/*',
        'accept-language': 'en-US,en;q=0.9,vi;q=0.8',
        'content-type': 'application/x-www-form-urlencoded',
        'origin': 'https://www.facebook.com',
        'priority': 'u=1, i',
        'referer': 'https://www.facebook.com/'+str(object_id),
        'sec-ch-prefers-color-scheme': 'light',
        'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"',
        'sec-ch-ua-full-version-list': '"Chromium";v="140.0.7339.208", "Not=A?Brand";v="24.0.0.0", "Google Chrome";v="140.0.7339.208"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-model': '""',
        'sec-ch-ua-platform': '"Windows"',
        'sec-ch-ua-platform-version': '"10.0.0"',
        'sec-fetch-dest': 'empty',
        'sec-fetch-mode': 'cors',
        'sec-fetch-site': 'same-origin',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36',
        'x-asbd-id': '359341',
        'x-fb-friendly-name': 'CometUFIFeedbackReactMutation',
        'x-fb-lsd': data['lsd'],
        'cookie': data['cookie'],
    }
    react_list = {"LIKE": "1635855486666999","LOVE": "1678524932434102","CARE": "613557422527858","HAHA": "115940658764963","WOW": "478547315650144","SAD": "908563459236466","ANGRY": "444813342392137"}
    json_data = {
        'av': str(data['user_id']),
        '__aaid': '0',
        '__user': str(data['user_id']),
        'fb_dtsg': data['fb_dtsg'],
        'jazoest': str(data['jazoest']),
        'lsd': str(data['lsd']),
        'fb_api_caller_class': 'RelayModern',
        'fb_api_req_friendly_name': 'CometUFIFeedbackReactMutation',
        'variables': '{"input":{"attribution_id_v2":"CometSinglePostDialogRoot.react,comet.post.single_dialog,via_cold_start,'+str(int(time.time()*1000))+',893597,,,","feedback_id":"'+encode_to_base64(str('feedback:'+object_id))+'","feedback_reaction_id":"'+str(react_list.get(type_react.upper()))+'","feedback_source":"OBJECT","is_tracking_encrypted":true,"tracking":["AZWEqXNx7ELYfHNA7b4CrfdPexzmIf2rUloFtOZ9zOxrcEuXq9Nr8cAdc1kP5DWdKx-DdpkffT5hoGfKYfh0Jm8VlJztxP7elRZBQe5FqkP58YxifFUwdqGzQnJPfhGupHYBjoq5I5zRHXPrEeuJk6lZPblpsrYQTO1aDBDb8UcDpW8F82ROTRSaXpL-T0gnE3GyKCzqqN0x99CSBp1lCZQj8291oXhMoeESvV__sBVqPWiELtFIWvZFioWhqpoAe_Em15uPs4EZgWgQmQ-LfgOMAOUG0TOb6wDVO75_PyQ4b8uTdDWVSEbMPTCglXWn5PJzqqN4iQzyEKVe8sk708ldiDug7SlNS7Bx0LknC7p_ihIfVQqWLQpLYK6h4JWZle-ugySqzonCzb6ay09yrsvupxPUGp-EDKhjyEURONdtNuP-Fl3Oi1emIy61-rqISLQc-jp3vzvnIIk7r_oA1MKT065zyX-syapAs-4xnA_12Un5wQAgwu5sP9UmJ8ycf4h1xBPGDmC4ZkaMWR_moqpx1k2Wy4IbdcHNMvGbkkqu12sgHWWznxVfZzrzonXKLPBVW9Y3tlQImU9KBheHGL_ADG_8D-zj2S9JG2y7OnxiZNVAUb1yGrVVrJFnsWNPISRJJMZEKiYXgTaHVbZBX6CdCrA7gO25-fFBvVfxp2Do3M_YKDc5Ttq1BeiZgPCKogeTkSQt1B67Kq7FTpBYJ05uEWLpHpk1jYLH8ppQQpSEasmmKKYj9dg7PqbHPMUkeyBtL69_HkdxtVhDgkNzh1JerLPokIkdGkUv0RALcahWQK4nR8RRU2IAFMQEp-FsNk_VKs_mTnZQmlmSnzPDymkbGLc0S1hIlm9FdBTQ59--zU4cJdOGnECzfZq4B5YKxqxs0ijrcY6T-AOn4_UuwioY"],"session_id":"'+data['session_id']+'","downstream_share_session_id":"'+str(data['session_id'])+'","downstream_share_session_origin_uri":"'+str(headers['referer'])+'","downstream_share_session_start_time":"'+str(int(time.time()*1000))+'","actor_id":"'+str(data['user_id'])+'","client_mutation_id":"1"},"useDefaultActor":false,"__relay_internal__pv__CometUFIReactionsEnableShortNamerelayprovider":false}',
        'server_timestamps': 'true',
        'doc_id': '24034997962776771',
    }
    try:
        # Thiết lập proxy cho session nếu có
        if proxy:
            data['session'].proxies = to_requests_proxies(proxy)
        response = data['session'].post('https://www.facebook.com/api/graphql/', headers=headers, data=json_data).text
        return True
    except Exception as e:
        return False
def react_post_defaul(data,object_id,type_react, proxy=None):
    prints(255,255,0,f'Đang thả {type_react} vào {object_id[:20]}       ',end='\r')

    react_list = {"LIKE": "1635855486666999","LOVE": "1678524932434102","CARE": "613557422527858","HAHA": "115940658764963","WOW": "478547315650144","SAD": "908563459236466","ANGRY": "444813342392137"}
    headers = {
        'accept': '*/*',
        'accept-language': 'en-US,en;q=0.9,vi;q=0.8',
        'content-type': 'application/x-www-form-urlencoded',
        'origin': 'https://www.facebook.com',
        'priority': 'u=1, i',
        'referer': 'https://www.facebook.com/'+str(object_id),
        'sec-ch-prefers-color-scheme': 'light',
        'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"',
        'sec-ch-ua-full-version-list': '"Chromium";v="140.0.7339.208", "Not=A?Brand";v="24.0.0.0", "Google Chrome";v="140.0.7339.208"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-model': '""',
        'sec-ch-ua-platform': '"Windows"',
        'sec-ch-ua-platform-version': '"10.0.0"',
        'sec-fetch-dest': 'empty',
        'sec-fetch-mode': 'cors',
        'sec-fetch-site': 'same-origin',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36',
        'x-asbd-id': '359341',
        'x-fb-friendly-name': 'CometUFIFeedbackReactMutation',
        'x-fb-lsd': data['lsd'],
        'cookie': data['cookie'],
    }

    json_data = {
        'av': str(data['user_id']),
        '__aaid': '0',
        '__user': str(data['user_id']),
        'fb_dtsg': data['fb_dtsg'],
        'jazoest': data['jazoest'],
        'lsd': data['lsd'],
        '__spin_r': '1027704617',
        '__spin_b': 'trunk',
        '__spin_t': '1759056792',
        '__crn': 'comet.fbweb.CometSinglePostDialogRoute',
        'fb_api_caller_class': 'RelayModern',
        'fb_api_req_friendly_name': 'CometUFIFeedbackReactMutation',
        'variables': '{"input":{"attribution_id_v2":"CometSinglePostDialogRoot.react,comet.post.single_dialog,via_cold_start,'+str(int(time.time()*1000))+',912367,,,","feedback_id":"'+encode_to_base64(str('feedback:'+object_id))+'","feedback_reaction_id":"'+str(react_list.get(type_react.upper()))+'","feedback_source":"OBJECT","is_tracking_encrypted":true,"tracking":["AZWEqXNx7ELYfHNA7b4CrfdPexzmIf2rUloFtOZ9zOxrcEuXq9Nr8cAdc1kP5DWdKx-DdpkffT5hoGfKYfh0Jm8VlJztxP7elRZBQe5FqkP58YxifFUwdqGzQnJPfhGupHYBjoq5I5zRHXPrEeuJk6lZPblpsrYQTO1aDBDb8UcDpW8F82ROTRSaXpL-T0gnE3GyKCzqqN0x99CSBp1lCZQj8291oXhMoeESvV__sBVqPWiELtFIWvZFioWhqpoAe_Em15uPs4EZgWgQmQ-LfgOMAOUG0TOb6wDVO75_PyQ4b8uTdDWVSEbMPTCglXWn5PJzqqN4iQzyEKVe8sk708ldiDug7SlNS7Bx0LknC7p_ihIfVQqWLQpLYK6h4JWZle-ugySqzonCzb6ay09yrsvupxPUGp-EDKhjyEURONdtNuP-Fl3Oi1emIy61-rqISLQc-jp3vzvnIIk7r_oA1MKT065zyX-syapAs-4xnA_12Un5wQAgwu5sP9UmJ8ycf4h1xBPGDmC4ZkaMWR_moqpx1k2Wy4IbdcHNMvGbkkqu12sgHWWznxVfZzrzonXKLPBVW9Y3tlQImU9KBheHGL_ADG_8D-zj2S9JG2y7OnxiZNVAUb1yGrVVrJFnsWNPISRJJMZEKiYXgTaHVbZBX6CdCrA7gO25-fFBvVfxp2Do3M_YKDc5Ttq1BeiZgPCKogeTkSQt1B67Kq7FTpBYJ05uEWLpHpk1jYLH8ppQQpSEasmmKKYj9dg7PqbHPMUkeyBtL69_HkdxtVhDgkNzh1JerLPokIkdGkUv0RALcahWQK4nR8RRU2IAFMQEp-FsNk_VKs_mTnZQmlmSnzPDymkbGLc0S1hIlm9FdBTQ59--zU4cJdOGnECzfZq4B5YKxqxs0ijrcY6T-AOn4_UuwioY"],"session_id":"'+str(data['session_id'])+'","downstream_share_session_id":"'+str(data['session_id'])+'","downstream_share_session_origin_uri":"'+str(headers['referer'])+'","downstream_share_session_start_time":"'+str(int(time.time()*1000))+'","actor_id":"'+data['user_id']+'","client_mutation_id":"1"},"useDefaultActor":false,"__relay_internal__pv__CometUFIReactionsEnableShortNamerelayprovider":false}',
        'server_timestamps': 'true',
        'doc_id': '24034997962776771',
    }
    try:
        # Thiết lập proxy cho session nếu có
        if proxy:
            data['session'].proxies = to_requests_proxies(proxy)
        response = data['session'].post('https://www.facebook.com/api/graphql/', headers=headers, data=json_data)
        return True
    except:
        return False
def react_stories(data,object_id, proxy=None):
    prints(255,255,0,f'Đang tim story {object_id[:20]}      ',end='\r')

    headers = {
        'accept': '*/*',
        'accept-language': 'en-US,en;q=0.9,vi;q=0.8',
        'content-type': 'application/x-www-form-urlencoded',
        'origin': 'https://www.facebook.com',
        'priority': 'u=1, i',
        'referer': 'https://www.facebook.com/',
        'sec-ch-prefers-color-scheme': 'light',
        'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"',
        'sec-ch-ua-full-version-list': '"Chromium";v="140.0.7339.208", "Not=A?Brand";v="24.0.0.0", "Google Chrome";v="140.0.7339.208"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-model': '""',
        'sec-ch-ua-platform': '"Windows"',
        'sec-ch-ua-platform-version': '"10.0.0"',
        'sec-fetch-dest': 'empty',
        'sec-fetch-mode': 'cors',
        'sec-fetch-site': 'same-origin',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36',
        'x-asbd-id': '359341',
        'x-fb-friendly-name': 'useStoriesSendReplyMutation',
        'x-fb-lsd': data['lsd'],
        'cookie': data['cookie']
    }

    json_data = {
        'av': str(data['user_id']),
        '__aaid': '0',
        '__user': str(data['user_id']),
        'fb_dtsg': data['fb_dtsg'],
        'jazoest': str(data['jazoest']),
        'lsd': data['lsd'],
        '__spin_r': '1027706548',
        '__spin_b': 'trunk',
        '__spin_t': '1759060256',
        '__crn': 'comet.fbweb.CometStoriesSuspenseViewerRoute',
        'fb_api_caller_class': 'RelayModern',
        'fb_api_req_friendly_name': 'useStoriesSendReplyMutation',
        'variables': '{"input":{"attribution_id_v2":"StoriesCometSuspenseRoot.react,comet.stories.viewer,via_cold_start,'+str(int(time.time()*1000))+',33592,,,","lightweight_reaction_actions":{"offsets":[0],"reaction":"❤️"},"message":"❤️","story_id":"'+str(object_id)+'","story_reply_type":"LIGHT_WEIGHT","actor_id":"'+str(data['user_id'])+'","client_mutation_id":"2"}}',
        'server_timestamps': 'true',
        'doc_id': '9697491553691692',
    }
    try:
        # Thiết lập proxy cho session nếu có
        if proxy:
            data['session'].proxies = to_requests_proxies(proxy)
        response = data['session'].post('https://www.facebook.com/api/graphql/',  headers=headers, data=json_data).json()
        if response['extensions']['is_final']==True:
            return True
        else:
            return False
    except Exception as e:
        return False
def react_post(data,link,type_react, proxy=None):
# {'success':True,'post_id':post_id,'permalink_id':permalink_id,'stories_id':stories_id,'page_id':page_id}
    res_object_id=get_post_id(data['session'],data['cookie'],link)
    # print(res_object_id)
    if res_object_id['stories_id']!='':
        return react_stories(data,res_object_id['stories_id'], proxy)
    elif res_object_id['permalink_id']!='':
        return react_post_perm(data,res_object_id['permalink_id'],type_react, proxy)
    elif res_object_id['post_id']!='':
        return react_post_defaul(data,res_object_id['post_id'],type_react, proxy)
def comment_fb(data,object_id,msg, proxy=None):
    prints(255,255,0,f'Đang comment vào {object_id[:20]}        ',end='\r')

    headers = {
        'accept': '*/*',
        'accept-language': 'en-US,en;q=0.9,vi;q=0.8',
        'content-type': 'application/x-www-form-urlencoded',
        'origin': 'https://www.facebook.com',
        'priority': 'u=1, i',
        'referer': 'https://www.facebook.com/',
        'sec-ch-prefers-color-scheme': 'light',
        'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"',
        'sec-ch-ua-full-version-list': '"Chromium";v="140.0.7339.208", "Not=A?Brand";v="24.0.0.0", "Google Chrome";v="140.0.7339.208"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-model': '""',
        'sec-ch-ua-platform': '"Windows"',
        'sec-ch-ua-platform-version': '"10.0.0"',
        'sec-fetch-dest': 'empty',
        'sec-fetch-mode': 'cors',
        'sec-fetch-site': 'same-origin',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36',
        'x-asbd-id': '359341',
        'x-fb-friendly-name': 'useCometUFICreateCommentMutation',
        'x-fb-lsd': data['lsd'],
        'cookie': data['cookie'],
    }

    json_data = {
        'av': data['user_id'],
        '__aaid': '0',
        '__user': str(data['user_id']),
        'fb_dtsg': data['fb_dtsg'],
        'jazoest': data['jazoest'],
        'lsd': data['lsd'],
        '__crn': 'comet.fbweb.CometHomeRoute',
        'fb_api_caller_class': 'RelayModern',
        'fb_api_req_friendly_name': 'useCometUFICreateCommentMutation',
        'variables': '{"feedLocation":"DEDICATED_COMMENTING_SURFACE","feedbackSource":110,"groupID":null,"input":{"client_mutation_id":"4","actor_id":"'+str(data['user_id'])+'","attachments":null,"feedback_id":"'+str(encode_to_base64('feedback:'+str(object_id)))+'","formatting_style":null,"message":{"ranges":[],"text":"'+msg+'"},"attribution_id_v2":"CometHomeRoot.react,comet.home,via_cold_start,'+str(int(time.time()*1000))+',521928,4748854339,,","vod_video_timestamp":null,"is_tracking_encrypted":true,"tracking":["AZX3K9tlBCG5xFInZx-hvHkdaGUGeTF2WOy5smtuctk2uhOd_YMY0HaF_dyAE8WU5PjpyFvAAM8x4Va39jb7YmcxubK8j4k8_16X1jtlc_TqtbWFukq-FUR93cTOBLEldliV6RILPNqYHH_a88DnwflDtg8NvluALzkLO-h8N8cxTQoSUQDPh206jaottUIfOxdZheWcqroL_1IaoZq9QuhwAUY4qu551-q7loObYLWHMcqA7XZFpDm6SPQ8Ne86YC3-sDPo093bfUGHae70FqOts742gWgnFy_t4t7TgRTmv1zsx0CXPdEh-xUx3bXPC6NEutzyNyku7Kdqgg1qTSabXknlJ7KZ_u9brQtmzs7BE_x4HOEwSBuo07hcm-UdqjaujBd2cPwf-Via-oMAsCsTywY-riGnW49EJhhycbj4HvshcHRDqk4iUTOaULV2CAOL7nGo5ACkUMoKbuWFl34uLoHhFJnpWaxPUef3ceL0ed19EChlYsnFl122VMJzRf6ymNtBQKbSfLkDF_1QYIofGvcRktaZOrrhnHdwihCPjBbHm17a3Cc3ax2KNJ6ViUjdj--KFE704jEjkJ9RXdZw3UIO-JjkvbCCeJ3Y-viGeank-vputYKtK1L05t2q5_6ool7PCIOufjNUrACbyeuOiLTyicyVvT013_jbYefSkhJ55PAtIqKn3JVbUpEWBYTWO8mkbU_UyjOnnhCZcagjWXYHKQ_Ne2gfLZN_WrpbEcLKdOtEm-l8J1RdnvYSTc13XVd85eL-k3da2OTamH7cJ_7bS6eJhQ0oSsrlGSJahq_JT9TV5IOffVeZWJ_SpcBwdPvzCRlMJIRljjSmgrCtfJrak8OgGtZM6jIZp6iZluUDlPEv1c_apazECx9CPC3pM1iu4QVdSdEzyBXbhul5hMDkSon4ahxJbWQ5ALpj-QAjfiCyz-aM0L5BqZLRug8_MdPk_ZWO3e70OX2LGHWKsd0ZGWP5kzpMqSMnkgTN5fGQ4A1QJ6EdEisqjclnSrD258ghVgKVEK9_PcIpGmmseB7fzrL1c5R65D4UZQq-kEpsuM42EhkAgfEEzrCTosmpRd7xibmd6aoVsOqCvJrvy_83bLE3-YTkhotHJeQxuLPWF1uvDSkhc_cs3ApJ1xFxHDZc5dikuMXne1azhKp5","{\\"assistant_caller\\":\\"comet_above_composer\\",\\"conversation_guide_session_id\\":\\"'+data['session_id']+'\\",\\"conversation_guide_shown\\":null}"],"feedback_source":"DEDICATED_COMMENTING_SURFACE","idempotence_token":"client:'+str(uuid.uuid4())+'","session_id":"'+data['session_id']+'"},"inviteShortLinkKey":null,"renderLocation":null,"scale":1,"useDefaultActor":false,"focusCommentID":null,"__relay_internal__pv__CometUFICommentAvatarStickerAnimatedImagerelayprovider":false,"__relay_internal__pv__IsWorkUserrelayprovider":false}',
        'server_timestamps': 'true',
        'doc_id': '9379407235517228',
    }
    try:
        # Thiết lập proxy cho session nếu có
        if proxy:
            data['session'].proxies = to_requests_proxies(proxy)
        response = data['session'].post('https://www.facebook.com/api/graphql/', headers=headers, data=json_data).json()
        if response and 'data' in response and 'comment_create' in response['data']:
            comment_text = response['data']['comment_create']['feedback_comment_edge']['node']['preferred_body']['text']
            prints(5,255,0,f'Đã comment {comment_text}',end='\r')
            if comment_text == msg:
                return True
        return False
    except Exception as e:
        # prints(255,0,0,f"Lỗi khi comment: {e}")
        return False
def dexuat_fb(data,object_id,msg, proxy=None):
    prints(255,255,0,f'Đang đề xuất Fanpage {object_id[:20]}        ',end='\r')

    if len(msg)<=25:
        msg+=' '*(26-len(msg))
    idempotence_token = str(uuid.uuid4()) + "_FEED"
    composer_session_id = str(uuid.uuid4())
    timestamp_ms = str(int(time.time() * 1000))
    component_id = str(random.randint(100000, 999999))
    headers = {
        'accept': '*/*',
        'accept-language': 'en-US,en;q=0.9,vi;q=0.8',
        'content-type': 'application/x-www-form-urlencoded',
        'origin': 'https://www.facebook.com',
        'priority': 'u=1, i',
        'referer': 'https://www.facebook.com/'+object_id,
        'sec-ch-prefers-color-scheme': 'light',
        'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"',
        'sec-ch-ua-full-version-list': '"Chromium";v="140.0.7339.208", "Not=A?Brand";v="24.0.0.0", "Google Chrome";v="140.0.7339.208"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-model': '""',
        'sec-ch-ua-platform': '"Windows"',
        'sec-ch-ua-platform-version': '"10.0.0"',
        'sec-fetch-dest': 'empty',
        'sec-fetch-mode': 'cors',
        'sec-fetch-site': 'same-origin',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36',
        'x-asbd-id': '359341',
        'x-fb-friendly-name': 'ComposerStoryCreateMutation',
        'x-fb-lsd': data['lsd'],
        'cookie': data['cookie']
    }
    variables_dict = {
        "input": {
            "composer_entry_point": "inline_composer",
            "composer_source_surface": "page_recommendation_tab",
            "idempotence_token": idempotence_token, 
            "source": "WWW",
            "audience": {"privacy": {"allow": [], "base_state": "EVERYONE", "deny": [], "tag_expansion_state": "UNSPECIFIED"}},
            "message": {"ranges": [], "text": msg}, 
            "with_tags_ids": None,
            "text_format_preset_id": "0",
            "page_recommendation": {"page_id": str(object_id), "rec_type": "POSITIVE"}, # SỬA: Thay bằng hàm get_page_id(target_id)
            "logging": {"composer_session_id": composer_session_id}, 
            "navigation_data": {
                "attribution_id_v2": f"ProfileCometReviewsTabRoot.react,comet.profile.reviews,unexpected,{timestamp_ms},{component_id},250100865708545,," # SỬA: Thay bằng biến động
            },
            "tracking": [None],
            "event_share_metadata": {"surface": "timeline"},
            "actor_id": str(data['user_id']), 
            "client_mutation_id": "1"
        },
        "feedLocation": "PAGE_SURFACE_RECOMMENDATIONS",
        "feedbackSource": 0,
        "focusCommentID": None,
        "gridMediaWidth": None,
        "groupID": None,
        "scale": 1,
        "privacySelectorRenderLocation": "COMET_STREAM",
        "checkPhotosToReelsUpsellEligibility": False,
        "renderLocation": "timeline",
        "useDefaultActor": False,
        "inviteShortLinkKey": None,
        "isFeed": False,
        "isFundraiser": False,
        "isFunFactPost": False,
        "isGroup": False,
        "isEvent": False,
        "isTimeline": True,
        "isSocialLearning": False,
        "isPageNewsFeed": False,
        "isProfileReviews": True,
        "isWorkSharedDraft": False,
        "hashtag": None,
        "canUserManageOffers": False,
        "__relay_internal__pv__CometUFIShareActionMigrationrelayprovider": True,
        "__relay_internal__pv__GHLShouldChangeSponsoredDataFieldNamerelayprovider": False,
        "__relay_internal__pv__GHLShouldChangeAdIdFieldNamerelayprovider": False,
        "__relay_internal__pv__CometUFI_dedicated_comment_routable_dialog_gkrelayprovider": False,
        "__relay_internal__pv__CometUFICommentAvatarStickerAnimatedImagerelayprovider": False,
        "__relay_internal__pv__IsWorkUserrelayprovider": False,
        "__relay_internal__pv__CometUFIReactionsEnableShortNamerelayprovider": False,
        "__relay_internal__pv__FBReels_enable_view_dubbed_audio_type_gkrelayprovider": False,
        "__relay_internal__pv__FBReels_deprecate_short_form_video_context_gkrelayprovider": True,
        "__relay_internal__pv__FeedDeepDiveTopicPillThreadViewEnabledrelayprovider": False,
        "__relay_internal__pv__CometImmersivePhotoCanUserDisable3DMotionrelayprovider": False,
        "__relay_internal__pv__WorkCometIsEmployeeGKProviderrelayprovider": False,
        "__relay_internal__pv__IsMergQAPollsrelayprovider": False,
        "__relay_internal__pv__FBReels_enable_meta_ai_label_gkrelayprovider": False,
        "__relay_internal__pv__FBReelsMediaFooter_comet_enable_reels_ads_gkrelayprovider": True,
        "__relay_internal__pv__StoriesArmadilloReplyEnabledrelayprovider": True,
        "__relay_internal__pv__FBReelsIFUTileContent_reelsIFUPlayOnHoverrelayprovider": True,
        "__relay_internal__pv__GroupsCometGYSJFeedItemHeightrelayprovider": 150,
        "__relay_internal__pv__StoriesShouldIncludeFbNotesrelayprovider": False,
        "__relay_internal__pv__GHLShouldChangeSponsoredAuctionDistanceFieldNamerelayprovider": False,
        "__relay_internal__pv__GHLShouldUseSponsoredAuctionLabelFieldNameV1relayprovider": False,
        "__relay_internal__pv__GHLShouldUseSponsoredAuctionLabelFieldNameV2relayprovider": False
    }
    json_data = {
        'av': str(data['user_id']),
        '__aaid': '0',
        '__user': str(data['user_id']),
        'fb_dtsg': data['fb_dtsg'],
        'jazoest': data['jazoest'],
        'lsd': data['lsd'],
        '__spin_r': '1027714720',
        '__spin_b': 'trunk',
        '__spin_t': '1759121560',
        '__crn': 'comet.fbweb.CometProfileReviewsTabRoute',
        'fb_api_caller_class': 'RelayModern',
        'fb_api_req_friendly_name': 'ComposerStoryCreateMutation',
        'variables': json.dumps(variables_dict),
        'variables': '{"input":{"composer_entry_point":"inline_composer","composer_source_surface":"page_recommendation_tab","idempotence_token":"'+str(uuid.uuid4()) + "_FEED"+'","source":"WWW","audience":{"privacy":{"allow":[],"base_state":"EVERYONE","deny":[],"tag_expansion_state":"UNSPECIFIED"}},"message":{"ranges":[],"text":"'+str(msg)+'"},"with_tags_ids":null,"text_format_preset_id":"0","page_recommendation":{"page_id":"'+str(object_id)+'","rec_type":"POSITIVE"},"logging":{"composer_session_id":"'+data['session_id']+'"},"navigation_data":{"attribution_id_v2":"ProfileCometReviewsTabRoot.react,comet.profile.reviews,unexpected,'+str(int(time.time()*1000))+','+str(random.randint(111111,999999))+',250100865708545,,;ProfileCometTimelineListViewRoot.react,comet.profile.timeline.list,via_cold_start,'+str(int(time.time()*1000))+','+str(random.randint(111111,999999))+',250100865708545,,"},"tracking":[null],"event_share_metadata":{"surface":"newsfeed"},"actor_id":"'+str(data['user_id'])+'","client_mutation_id":"1"},"feedLocation":"PAGE_SURFACE_RECOMMENDATIONS","feedbackSource":0,"focusCommentID":null,"gridMediaWidth":null,"groupID":null,"scale":1,"privacySelectorRenderLocation":"COMET_STREAM","checkPhotosToReelsUpsellEligibility":false,"renderLocation":"timeline","useDefaultActor":false,"inviteShortLinkKey":null,"isFeed":false,"isFundraiser":false,"isFunFactPost":false,"isGroup":false,"isEvent":false,"isTimeline":true,"isSocialLearning":false,"isPageNewsFeed":false,"isProfileReviews":true,"isWorkSharedDraft":false,"hashtag":null,"canUserManageOffers":false,"__relay_internal__pv__CometUFIShareActionMigrationrelayprovider":true,"__relay_internal__pv__GHLShouldChangeSponsoredDataFieldNamerelayprovider":false,"__relay_internal__pv__GHLShouldChangeAdIdFieldNamerelayprovider":false,"__relay_internal__pv__CometUFI_dedicated_comment_routable_dialog_gkrelayprovider":false,"__relay_internal__pv__CometUFICommentAvatarStickerAnimatedImagerelayprovider":false,"__relay_internal__pv__IsWorkUserrelayprovider":false,"__relay_internal__pv__CometUFIReactionsEnableShortNamerelayprovider":false,"__relay_internal__pv__FBReels_enable_view_dubbed_audio_type_gkrelayprovider":false,"__relay_internal__pv__FBReels_deprecate_short_form_video_context_gkrelayprovider":true,"__relay_internal__pv__FeedDeepDiveTopicPillThreadViewEnabledrelayprovider":false,"__relay_internal__pv__CometImmersivePhotoCanUserDisable3DMotionrelayprovider":false,"__relay_internal__pv__WorkCometIsEmployeeGKProviderrelayprovider":false,"__relay_internal__pv__IsMergQAPollsrelayprovider":false,"__relay_internal__pv__FBReels_enable_meta_ai_label_gkrelayprovider":false,"__relay_internal__pv__FBReelsMediaFooter_comet_enable_reels_ads_gkrelayprovider":true,"__relay_internal__pv__StoriesArmadilloReplyEnabledrelayprovider":true,"__relay_internal__pv__FBReelsIFUTileContent_reelsIFUPlayOnHoverrelayprovider":true,"__relay_internal__pv__GroupsCometGYSJFeedItemHeightrelayprovider":150,"__relay_internal__pv__StoriesShouldIncludeFbNotesrelayprovider":false,"__relay_internal__pv__GHLShouldChangeSponsoredAuctionDistanceFieldNamerelayprovider":false,"__relay_internal__pv__GHLShouldUseSponsoredAuctionLabelFieldNameV1relayprovider":false,"__relay_internal__pv__GHLShouldUseSponsoredAuctionLabelFieldNameV2relayprovider":false}',
        'server_timestamps': 'true',
        'doc_id': '24952395477729516',
    }
    try:
        # Thiết lập proxy cho session nếu có
        if proxy:
            data['session'].proxies = to_requests_proxies(proxy)
        response = data['session'].post('https://www.facebook.com/api/graphql/', headers=headers, data=json_data).json()
        with open('text.txt','w+',encoding='utf-8') as f:
            f.write('res dexuat: '+str(response))

        if response and 'data' in response and 'story_create' in response['data']:
            post_id = response['data']['story_create']['profile_review_edge']['node']['post_id']
            my_id = response['data']['story_create']['profile_review_edge']['node']['feedback']['owning_profile']['id']
            link_post = f'https://www.facebook.com/{my_id}/posts/{post_id}'
            link_p=get_lin_share(data,link_post, proxy)
            # prints(5,255,0,f'Link bài đánh giá: {link_p}')
            return link_p
        return False
    except Exception as e:
        # prints(5,255,0,f'Lỗi khi đánh giá Fanpage: {e}')
        return False
def wallet(authorization, proxy=None):
    headers = {
        'User-Agent': 'Dart/3.3 (dart:io)',
        # 'Accept-Encoding': 'gzip',
        'Content-Type': 'application/json',
        'lang': 'en',
        'version': '37',
        'origin': 'app',
        'authorization': authorization,
        'visitor': 'QD4A.200805.003',
    }
    try:
        # BUMX API không dùng proxy
        response = requests.get('https://api-v2.bumx.vn/api/business/wallet', headers=headers).json()
        return response['data']['balance']
    except Exception as e:
        return f"Lỗi: {str(e)}"
def load(session,authorization,job, proxy=None):
    prints(255,255,0,f'Đang mở nhiệm vụ...',end='\r')

    headers = {
        'User-Agent': 'Dart/3.3 (dart:io)',
        # 'Accept-Encoding': 'gzip',
        'Content-Type': 'application/json',
        'lang': 'en',
        'version': '37',
        'origin': 'app',
        'authorization': authorization,
        'visitor': 'QD4A.200805.003',
    }

    json_data = {
        'buff_id': job['buff_id']
    }
    try:
        # BUMX API không dùng proxy - tạo session mới
        bumx_session = requests.Session()
        response = bumx_session.post('https://api-v2.bumx.vn/api/buff/load-mission', headers=headers, json=json_data).json()
        return response
    except KeyboardInterrupt:
        exit(0)
    except Exception as e:
        prints(255,0,0,f'Lỗi khi tải thông tin NV: {e}')

def get_job(session,authorization, proxy=None):
    prints(255,255,0,f'Đang lấy nhiệm vụ...',end='\r')

    headers = {
        'User-Agent': 'Dart/3.3 (dart:io)',
        # 'Accept-Encoding': 'gzip',
        'lang': 'en',
        'version': '37',
        'origin': 'app',
        'authorization': authorization,
        'visitor': 'QD4A.200805.005',
    }
    params = {
        'is_from_mobile': 'true',
    }
    response = None
    try:
        # BUMX API không dùng proxy - tạo session mới
        bumx_session = requests.Session()
        response = bumx_session.get('https://api-v2.bumx.vn/api/buff/mission', params=params, headers=headers,timeout=10)
    except Exception as e:
        if response:
            print(response)
        prints(255,0,0,f'Lỗi khi lấy NV: {e}')
        return []

    if not response:
        return []
    
    try:
        response_data = response.json()
        print(Fore.LIGHTWHITE_EX+f"Đã tìm thấy {response_data['count']} NV",end='\r')
    except:
        print(response)
        return []
    
    JOB=[]
    for i in response_data['data']:
        json_job={
            "_id":i['_id'],
            "buff_id":i['buff_id'],
            "type":i['type'],
            "name":i['name'],
            "status":i['status'],
            "object_id":i['object_id'],
            "business_id":i['business_id'],
            "mission_id":i['mission_id'],
            "create_date":i['create_date'],
            "note":i['note'],
            "require":i['require'],
        }
        JOB.insert(0,json_job)
    return JOB
def reload(session,authorization,type_job, proxy=None):
    prints(255,255,0,f'Đang nhấn tải danh sách nhiệm vụ...',end='\r')

    headers = {
        'User-Agent': 'Dart/3.3 (dart:io)',
        # 'Accept-Encoding': 'gzip',
        'Content-Type': 'application/json',
        'lang': 'en',
        'version': '37',
        'origin': 'app',
        'authorization':authorization,
        'visitor': 'QD4A.200805.003',
    }

    json_data = {
        'type': type_job,
    }
    try:
        # BUMX API không dùng proxy - tạo session mới
        bumx_session = requests.Session()
        response = bumx_session.post('https://api-v2.bumx.vn/api/buff/get-new-mission', headers=headers, json=json_data).json()
    except Exception as e:
        prints(255,0,0,f'Lỗi khi lấy NV: {e}')
        return reload(session,authorization,type_job)
def get_object_id(link):
    headers = {
        'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'accept-language': 'en-US,en;q=0.9',
        'priority': 'u=0, i',
        'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"',
        'sec-fetch-dest': 'document',
        'sec-fetch-mode': 'navigate',
        'sec-fetch-site': 'none',
        'sec-fetch-user': '?1',
        'upgrade-insecure-requests': '1',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36',
    }

    try:
        response = requests.get(link,headers=headers).text
        object_id=re.findall('"post_id":".*?"',response)[0].split('":"')[1].split('"')[0]
        if 'permalink.php' in str(response):
            return {'object_id':object_id,'permalink':'yes'}
        else:
            return {'object_id':object_id,'permalink':'no'}
    except KeyboardInterrupt:
        exit(0)
    except:
        return ''
def submit(session,authorization,job,reslamjob,res_load, proxy=None):
    prints(255,255,0,f'Đang nhấn hoàn thành nhiệm vụ',end='\r')

    # print(f'{Fore.YELLOW} job: {job}')
    # job_json={
    #     "_id":i['_id'],
    #     "buff_id":i['buff_id'],
    #     "type":i['type'],
    #     "name":i['name'],
    #     "status":i['status'],
    #     "object_id":i['object_id'],
    #     "business_id":i['business_id'],
    #     "mission_id":i['mission_id'],
    #     "create_date":i['create_date'],
    #     "note":i['note'],
    #     "require":i['require'],
    # }
    headers = {
        'User-Agent': 'Dart/3.3 (dart:io)',
        # 'Accept-Encoding': 'gzip',
        'Content-Type': 'application/json',
        'lang': 'en',
        'version': '37',
        'origin': 'app',
        'authorization': authorization,
        'visitor': 'QD4A.200805.003',
    }
# like_facebook: thả cảm xúc bài viết,like_poster:comment FB ,review_facebook:Đánh giá fanpage
    if job['type']=='like_facebook':
        json_data = {
            'buff_id': job['buff_id'],
            'comment': 'tt nha',
            'comment_id': None,
            'code_submit': None,
            'attachments': [],
            'link_share': '',
            'code': '',
            'is_from_mobile': True,
            'type': 'like_facebook',
            'sub_id': None,
            'data': None,
        }
    elif job['type']=='like_poster':
        json_data = {
            'buff_id': job['buff_id'],
            'comment': res_load['data'],
            'comment_id': res_load['comment_id'],
            'code_submit': None,
            'attachments': [],
            'link_share': '',
            'code': '',
            'is_from_mobile': True,
            'type': 'like_poster',
            'sub_id': None,
            'data': None,
        }
    elif job['type']=='review_facebook':
        json_data = {
            'buff_id': job['buff_id'],
            'comment': 'Helo Bạn chúc Bạn sức khỏe ',
            'comment_id': None,
            'code_submit': None,
            'attachments': [],
            'link_share': reslamjob,
            'code': '',
            'is_from_mobile': True,
            'type': 'review_facebook',
            'sub_id': None,
            'data': None,
        }
    try:
        # BUMX API không dùng proxy - tạo session mới
        bumx_session = requests.Session()
        response = bumx_session.post('https://api-v2.bumx.vn/api/buff/submit-mission', headers=headers, json=json_data).json()
        # prints(255,255,0,f'res SUBMIT: {response}')
        if response and 'success' in response:
            _xu=str(response).split('cộng ')[1].split(',')[0]
            sonvdalam=str(response).split('làm: ')[1].split("'")[0]
            if response['success']==True:
                # prints(5,255,0,f'{response['message']}, ',end='')
                return [True,_xu,sonvdalam]
        return [False,'0','0']
    except Exception as e:
        # prints(255,0,0,f'Lỗi khi submit: {e}')
        return [False,'0','0']
    

def report(session,authorization,job, proxy=None):
    prints(255,255,0,f'Đang báo lỗi...',end='\r')

    headers = {
        'User-Agent': 'Dart/3.3 (dart:io)',
        # 'Accept-Encoding': 'gzip',
        'Content-Type': 'application/json',
        'lang': 'en',
        'version': '37',
        'origin': 'app',
        'authorization': authorization,
        'visitor': 'QD4A.200805.003',
    }

    json_data = {
        'buff_id': job['buff_id'],
    }
    try:
        # BUMX API không dùng proxy - tạo session mới
        bumx_session = requests.Session()
        response = bumx_session.post('https://api-v2.bumx.vn/api/buff/report-buff', headers=headers, json=json_data).json()
    except:
        return report(session,authorization,job)
    # print(Fore.RED+f'res report: {response}')
def lam_job(data,jobs,type_job_doing, current_proxy=None):
    prints(255,255,0,f'Đang làm NV...',end='\r')

# like_facebook: thả cảm xúc bài viết,like_poster:comment FB ,review_facebook:Đánh giá fanpage
    # prints(5,255,0,f'JOBs: {jobs}')
    # prints(5,255,0,f'type: {type_job_doing}')
    post_id=''
    msg=''
    link='https://www.facebook.com/'+jobs['object_id']
    if type_job_doing=='review_facebook':
        res_get_post_id=get_post_id(data['session'],data['cookie'],link)
        return dexuat_fb(data,res_get_post_id['page_id'],jobs['data'], current_proxy)
        # return dexuat(data['id'], data['fb_dtsg'], data['jazoest'], data['session'], data['headers'], jobs['object_id'], jobs['data'])
    elif type_job_doing=='like_facebook':
        react_type = 'LIKE'
        if 'like' in jobs['icon'].lower():
            react_type='LIKE'
        elif 'love' in jobs['icon'].lower() or 'thuongthuong' in jobs['icon'].lower():
            react_type='LOVE'
        elif 'care' in jobs['icon'].lower():
            react_type='CARE'
        elif 'wow' in jobs['icon'].lower():
            react_type='WOW'
        elif 'sad' in jobs['icon'].lower():
            react_type='SAD'
        elif 'angry' in jobs['icon'].lower():
            react_type='ANGRY'
        elif 'haha' in jobs['icon'].lower():
            react_type='HAHA'
        return react_post(data,'https://www.facebook.com/'+str(jobs['object_id']),react_type.upper(), current_proxy)
    elif type_job_doing=='like_poster':
# {'success':True,'post_id':post_id,'permalink_id':permalink_id,'stories_id':stories_id,'page_id':page_id}
        res_get_post_id=get_post_id(data['session'],data['cookie'],link)
        if res_get_post_id['post_id']!='':
            return comment_fb(data,res_get_post_id['post_id'],jobs['data'], current_proxy)
        elif res_get_post_id['permalink_id']!='':
            return comment_fb(data,res_get_post_id['permalink_id'],jobs['data'], current_proxy)
        
def countdown(seconds):

    for i in range(seconds, 0, -1):
        # [TLTOOL]
        print('[TLTOOL] ', end='')
        print(f"⏳ {i}s...", end='\r')
        time.sleep(1)

    print(' ' * 50, end='\r')


def get_lin_share(data,link, proxy=None):
    headers = {
        'accept': '*/*',
        'accept-language': 'vi,en;q=0.9',
        'content-type': 'application/x-www-form-urlencoded',
        'origin': 'https://www.facebook.com',
        'priority': 'u=1, i',
        'referer': link,
        'sec-ch-prefers-color-scheme': 'dark',
        'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"',
        'sec-ch-ua-full-version-list': '"Chromium";v="140.0.7339.208", "Not=A?Brand";v="24.0.0.0", "Google Chrome";v="140.0.7339.208"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-model': '""',
        'sec-ch-ua-platform': '"Windows"',
        'sec-ch-ua-platform-version': '"10.0.0"',
        'sec-fetch-dest': 'empty',
        'sec-fetch-mode': 'cors',
        'sec-fetch-site': 'same-origin',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36',
        'x-asbd-id': '359341',
        'x-fb-friendly-name': 'useLinkSharingCreateWrappedUrlMutation',
        'x-fb-lsd': data['lsd'],
        'cookie': data['cookie'],
    }

    data = {
        'av': data['user_id'],
        '__aaid': '0',
        '__user': data['user_id'],
        'fb_dtsg': data['fb_dtsg'],
        'jazoest': data['jazoest'],
        'lsd': data['lsd'],
        '__crn': 'comet.fbweb.CometSinglePostDialogRoute',
        'fb_api_caller_class': 'RelayModern',
        'fb_api_req_friendly_name': 'useLinkSharingCreateWrappedUrlMutation',
        'variables': '{"input":{"client_mutation_id":"3","actor_id":"'+str(data['user_id'])+'","original_content_url":"'+link+'","product_type":"UNKNOWN_FROM_DEEP_LINK"}}',
        'server_timestamps': 'true',
        'doc_id': '30568280579452205',
    }
    try:
        proxies = to_requests_proxies(proxy) if proxy else None
        response = requests.post('https://www.facebook.com/api/graphql/',  headers=headers, data=data, proxies=proxies).json()
        # prints(5,255,0,f'Link share của post: {response['data']['xfb_create_share_url_wrapper']['share_url_wrapper']['wrapped_url']}')
        if response and 'data' in response and 'xfb_create_share_url_wrapper' in response['data']:
            return response['data']['xfb_create_share_url_wrapper']['share_url_wrapper']['wrapped_url']
        return ''
    except Exception as e:
        prints(255,0,0,f'Lỗi khi lấy link share của post: {e}')
        return ''
def add_account_fb(session,authorization,user_id, proxy=None):
    headers = {
        # 'User-Agent': 'Dart/3.3 (dart:io)',
        # 'Accept-Encoding': 'gzip',
        'Content-Type': 'application/json',
        'lang': 'en',
        'version': '37',
        'origin': 'app',
        'authorization': authorization,
        'visitor': 'QD4A.200805.003',
    }

    json_data = {
        'link': f'https://www.facebook.com/profile.php?id={str(user_id)}',
    }
    try:
        # BUMX API không dùng proxy - tạo session mới
        bumx_session = requests.Session()
        response = bumx_session.post('https://api-v2.bumx.vn/api/account-facebook/connect-link', headers=headers, json=json_data).json()
        prints(255,255,0,f'Khai báo tài khoản FB: {response['message']}')
    except Exception as e:
        prints(255,0,0,f'Lỗi khai báo tài khoản FB: {str(e)}')
def rgb(r, g, b, text):
    return f"\033[38;2;{r};{g};{b}m{text}\033[0m"
def print_state(status_job,_xu,jobdalam,dahoanthanh,tongcanhoanthanh,type_job,sodu):
    now=datetime.now().strftime("%H:%M:%S")
    status_job,_xu,jobdalam,dahoanthanh,tongcanhoanthanh,type_job=str(status_job),str(_xu),str(jobdalam),str(dahoanthanh),str(tongcanhoanthanh),str(type_job)
    type_NV={
        'like_facebook':'CAMXUC',
        'like_poster':'COMMENT',
        'review_facebook':'FANPAGE',
    }

    print(f'{Fore.LIGHTGREEN_EX}[{Fore.LIGHTWHITE_EX+now+Fore.LIGHTGREEN_EX}][{Fore.LIGHTWHITE_EX+str(dahoanthanh)+'/'+tongcanhoanthanh+Fore.LIGHTGREEN_EX}]{Fore.LIGHTGREEN_EX}[{'\033[38;5;208m'+'BUMX'}{Fore.LIGHTGREEN_EX}][{Fore.LIGHTWHITE_EX+rgb(3, 252, 252,type_NV.get(type_job))+Fore.LIGHTGREEN_EX}]{Fore.LIGHTGREEN_EX}[{rgb(0,255,0,status_job.upper()) if status_job.lower()=='complete' else rgb(255,255,0,status_job)}{Fore.LIGHTGREEN_EX}][{Fore.LIGHTWHITE_EX+'+'+_xu.replace(' ','')+Fore.LIGHTGREEN_EX}][{Fore.LIGHTWHITE_EX+'Đã làm:'+jobdalam+Fore.LIGHTGREEN_EX}][Số dư: {sodu}]')
def rotate_proxy():
    """Xoay sang proxy tiếp theo và kiểm tra live"""
    global proxy_rotator
    if not proxy_rotator or not proxy_rotator.has_proxy():
        return None
    
    tried = 0
    prints(255,255,0,f'🔄 Đang tìm proxy live...')
    while tried < len(proxy_rotator.proxies):
        new_proxy = proxy_rotator.rotate()
        prints(255,255,0,f'🔍 Kiểm tra proxy: {new_proxy}')
        if check_proxy_fast(new_proxy):
            proxy_ip = get_proxy_info(new_proxy)
            prints(0,255,0,f'✅ Proxy live: {new_proxy} (IP: {proxy_ip})')
            return new_proxy
        else:
            prints(255,0,0,f'❌ Proxy die: {new_proxy}')
        tried += 1
    
    prints(255,0,0,f'❌ Không tìm thấy proxy live nào!')
    return None

def main_bumx_for_account(authorization,cookie,list_type_job,SO_NV,delay1,delay2):
    global proxy_rotator
    
    # Lấy proxy hiện tại
    current_proxy = proxy_rotator.current() if proxy_rotator else None
    if current_proxy:
        proxy_ip = get_proxy_info(current_proxy)
        prints(0,255,255,f'🔗 Đang sử dụng proxy: {current_proxy}')
        prints(0,255,255,f'🌐 IP public: {proxy_ip}')
    else:
        prints(255,255,0,f'⚠️  Không sử dụng proxy')
    
    prints(5,255,0,f'Số dư: {wallet(authorization, None)}')
    if current_proxy and not check_proxy_fast(current_proxy):
        prints(255,255,0,f'❌ Proxy hiện tại chết, đang xoay sang proxy khác...')
        current_proxy = rotate_proxy()
        if current_proxy:
            proxy_ip = get_proxy_info(current_proxy)
            prints(0,255,255,f'✅ Đã chuyển sang proxy mới: {current_proxy}')
            prints(0,255,255,f'🌐 IP public: {proxy_ip}')
        else:
            prints(255,0,0,f'❌ Không còn proxy live, tiếp tục không proxy.')
            current_proxy = None

    # data=get_data_fb(cookie)
    data=facebook_info(cookie, current_proxy)
    if data['success']==False:
        prints(255,0,0,f'Vui lòng lấy lại cookie và thử lại sau!')
        return
    else:
        prints(5,255,0,f'{data['user_id']} - {data['name']}')
        add_account_fb(data['session'],authorization,data['user_id'])
    prints(5,255,0,f'Đăng nhập thành công vào tài khoản: {data['name']}')
    if data is None:
        print("data is None")
        exit(1)
    SO_NV1=SO_NV
    demht=0
    demsk=0
    tong = 0
    while tong < SO_NV1:
        tong += 1
        if tong>=SO_NV:
            return
        try:
            if len(list_type_job)==0:
                prints(5,255,0,f'Đã hết nhiệm vụ, thử lại sau!')
            for type_job in list_type_job:
                reload(data['session'],authorization,type_job)
            JOB=get_job(data['session'],authorization)
            prints(255,255,0,f'Đang delay 4s    ',end='\r')
            time.sleep(4)
            if len(JOB)==0:
                for type_job in list_type_job:
                    reload(data['session'],authorization,type_job)
            else:
                for job in JOB:
                    try:
                        # print(job)
                        res_load=load(data['session'],authorization,job)
                        # print(res_load)
                        prints(255,255,0,f'Đang delay 6s    ',end='\r')
                        time.sleep(6)
                        if 'success' in str(res_load) and job['type'] in list_type_job:
                            delay=random.choice([delay1,delay2])
                            start_job=time.time()
                            # input(Fore.LIGHTCYAN_EX+'enter for continue')
                            status_job=lam_job(data,res_load,job['type'], current_proxy)
                            # prints(255,255,0,f'res lam job: {status_job}')
                            if status_job!=False and start_job!='':
                                # True,_xu,sonvdalam
                                res_submit=submit(data['session'],authorization,job,status_job,res_load)
                                if not res_submit[0]:
                                    time.sleep(4)
                                    report(data['session'],authorization,job)
                                    time.sleep(4)
                                    SO_NV-=1
                                    demsk+=1
                                    prints(255,255,0,f'Không thể hoàn thành nhiệm vụ này, nên đã bỏ qua nó {demsk} - số dư: {wallet(authorization, None)}')
                                else:
                                    SO_NV-=1
                                    demht+=1
                                    status_job='complete'
                                    _xu=res_submit[1]
                                    jobdalam=res_submit[2]
                                    dahoanthanh=demht
                                    tongcanhoanthanh=SO_NV1
                                    type_job=job['type']
                                    print_state(status_job,_xu,jobdalam,dahoanthanh,tongcanhoanthanh,type_job,wallet(authorization, None))
                                    # prints(5,255,0,f'Đã hoàn thành {demht}/{SO_NV1} số dư: {wallet(authorization)}')
                                countdown(int(delay-(time.time()-start_job)))
                            else:
                                time.sleep(4)
                                report(data['session'],authorization,job)
                                time.sleep(4)
                                SO_NV-=1
                                demsk+=1
                                prints(255,255,0,f'Không thể hoàn thành nhiệm vụ này, nên đã bỏ qua nó {demsk} - số dư: {wallet(authorization, None)}')

                        else:
                            report(data['session'],authorization,job)
                    except KeyboardInterrupt:
                        exit(0)
        except Exception as e:
            prints(255,0,0,f'Lỗi khi chạy: {e}')
            SO_NV-=1
        except KeyboardInterrupt:
            prints(5,255,0,f'Số nhiệm vụ đã hoàn thành: {demht}')
            prints(5,255,0,f'Số nhiệm vụ đã bỏ qua: {demsk}')
            prints(5,255,0,f'Tổng: {demsk+demht}')
            exit(0)
    prints(5,255,0,f'Số nhiệm vụ đã hoàn thành: {demht}')
    prints(5,255,0,f'Số nhiệm vụ đã bỏ qua: {demsk}')
    prints(5,255,0,f'Tổng: {demsk+demht}')
def setup():
    # ================== PROXY SETUP ==================
    global proxy_list, proxy_rotator
    proxy_list = []
    proxy_rotator = None
    
    if os.path.exists('ctool-proxy-vip.json'):
        prints(66, 245, 245,f'Phát hiện file proxy đã lưu.')
        x=input(Fore.LIGHTWHITE_EX+'Bạn có muốn dùng lại proxy đã lưu không? (y/n): ')
        if x=='y':
            try:
                with open('ctool-proxy-vip.json', 'r') as f:
                    proxy_list = json.load(f)
                proxy_rotator = ProxyRotator(proxy_list)
                prints(0,255,0,f'Đã tải {len(proxy_list)} proxy từ file.')
            except:
                prints(255,0,0,f'Lỗi đọc file proxy, sẽ nhập mới.')
                proxy_list = add_proxy()
                proxy_rotator = ProxyRotator(proxy_list)
                with open('ctool-proxy-vip.json', 'w') as f:
                    json.dump(proxy_list, f)
        else:
            proxy_list = add_proxy()
            proxy_rotator = ProxyRotator(proxy_list)
            with open('ctool-proxy-vip.json', 'w') as f:
                json.dump(proxy_list, f)
    else:
        prints(66, 245, 245,f'Chưa có file proxy, sẽ nhập mới.')
        proxy_list = add_proxy()
        proxy_rotator = ProxyRotator(proxy_list)
        if proxy_list:
            with open('ctool-proxy-vip.json', 'w') as f:
                json.dump(proxy_list, f)
    
    # ================== AUTH SETUP ==================
    if os.path.exists('ctool-bumx-auth.txt'):
        x=input(Fore.LIGHTWHITE_EX+'Bạn có muốn dùng lại authorization Bumx đã lưu không? (y/n): ')
        if x=='n':
            authorization=input(Fore.LIGHTWHITE_EX+'Nhập authorization Bumx của bạn: ')
            prints(5,255,0,f'Số dư {wallet(authorization, None)}')
            with open('ctool-bumx-auth.txt','w+',encoding='utf-8') as f:
                f.write(authorization)
    else:
        authorization=input(Fore.LIGHTWHITE_EX+'Nhập authorization Bumx của bạn: ')
        prints(5,255,0,f'Số dư {wallet(authorization, None)}')
        with open('ctool-bumx-auth.txt','w+',encoding='utf-8') as f:
            f.write(authorization)
        prints(5,255,0,f'Đã lưu authentication vào file ctool-bumx-auth.txt')


    list_cookies=[]
    if os.path.exists('ctool-bumx-list-cookie-FB.txt'):
        x=input(Fore.LIGHTWHITE_EX+'Bạn có muốn dùng lại coookie FB đã lưu không? (y/n): ')
        if x=='n':
            while True:
                x=input(Fore.LIGHTWHITE_EX+'Nhập cookie của tài khoản FB (enter để dừng nhập): ')
                if x=='':
                    break
                else:
                    list_cookies.append(x)
            with open('ctool-bumx-list-cookie-FB.txt','w+',encoding='utf-8') as f:
                json.dump(list_cookies,f)
            prints(5,255,0,f'Đã lưu cookie vào file ctool-bumx-list-cookie-FB.txt')
    else:
        while True:
            x=input(Fore.LIGHTWHITE_EX+'Nhập cookie của tài khoản FB (enter để dừng nhập): ')
            if x=='':
                break
            else:
                list_cookies.append(x)
        with open('ctool-bumx-list-cookie-FB.txt','w+',encoding='utf-8') as f:
            json.dump(list_cookies,f)
        prints(5,255,0,f'Đã lưu cookie vào file ctool-bumx-list-cookie-FB.txt')

    if os.path.exists('ctool-bumx-config.txt'):
        x=input('Bạn có muốn sử dụng lại cấu hình đã lưu không? (y/n): ')
        if x=='n':
            list_type_job=[]
            prints(66, 245, 245,f'''
        Các loại nhiệm vụ:
         1. Thả cảm xúc bài viết
         2. Comment vào bài viết
         3. Đánh giá Fanpage
        Nhập STT các loại NV cần làm (có thể nhập nhiều loại ví dụ 12) : ''',end='')
            x=input()
            for i in x:
                if i=='1':
                    list_type_job.append('like_facebook')
                elif i=='2':
                    list_type_job.append('like_poster')
                elif i=='3':
                    list_type_job.append('review_facebook')
                else:
                    prints(255,0,0,f'Nhập sai, vui lòng chạy lại tool và nhập lại!')
                    exit(1)
            SO_NV=int(input('Làm bao nhiêu NV thì dừng: '))
            delay1=int(input('Nhập delay tối thiểu khi làm job: '))
            delay2=int(input('Nhập delay tối đa khi làm job: '))
            json_config={
                'list_type_job':list_type_job,
                'SO_NV':SO_NV,
                'delay1':delay1,
                'delay2':delay2,
            }
            with open('ctool-bumx-config.txt','w+',encoding='utf-8') as f:
                json.dump(json_config,f)
    else:
        list_type_job=[]
        prints(66, 245, 245,f'''
    Các loại nhiệm vụ:
     1. Thả cảm xúc bài viết
     2. Comment vào bài viết
     3. Đánh giá Fanpage
    Nhập STT các loại NV cần làm (có thể nhập nhiều loại ví dụ 12) : ''',end='')
        x=input()
        for i in x:
            if i=='1':
                list_type_job.append('like_facebook')
            elif i=='2':
                list_type_job.append('like_poster')
            elif i=='3':
                list_type_job.append('review_facebook')
            else:
                prints(255,0,0,f'Nhập sai, vui lòng chạy lại tool và nhập lại!')
                exit(1)
        SO_NV=int(input('Làm bao nhiêu NV thì dừng: '))
        delay1=int(input('Nhập delay tối thiểu khi làm job: '))
        delay2=int(input('Nhập delay tối đa khi làm job: '))
        json_config={
            'list_type_job':list_type_job,
            'SO_NV':SO_NV,
            'delay1':delay1,
            'delay2':delay2,
        }
        with open('ctool-bumx-config.txt','w+',encoding='utf-8') as f:
            json.dump(json_config,f)


if __name__=='__main__':
    banner()
    while True:
        prints(17, 235, 242,"""
 1. Cấu hình auth Bumx và cookie Fb để chạy tool
 2. Chạy tool Bumx FB đa cookie

""")
        x=input(Fore.LIGHTCYAN_EX+'[Nhập]: ')
        if int(x)>2 and int(x)<1:
            prints(255,0,0,f'Nhập sai, vui lòng nhập lại!')
        else:
            if int(x)==1:
                setup()
            else:
                # Tải proxy từ file đã lưu
                if os.path.exists('ctool-proxy-vip.json'):
                    try:
                        with open('ctool-proxy-vip.json', 'r') as f:
                            proxy_list = json.load(f)
                        proxy_rotator = ProxyRotator(proxy_list)
                        prints(0,255,0,f'Đã tải {len(proxy_list)} proxy từ file.')
                    except:
                        prints(255,0,0,f'Lỗi đọc file proxy, sẽ chạy không proxy.')
                        proxy_list = []
                        proxy_rotator = None
                else:
                    prints(255,255,0,f'Không tìm thấy file proxy, sẽ chạy không proxy.')
                    proxy_list = []
                    proxy_rotator = None
                
                try:
                    with open('ctool-bumx-list-cookie-FB.txt','r',encoding='utf-8') as f:
                        list_cookies = json.load(f)
                    with open('ctool-bumx-auth.txt','r',encoding='utf-8') as f:
                        authorization=f.read()
                    with open('ctool-bumx-config.txt','r',encoding='utf-8') as f:
                        config=json.load(f)
                except Exception as e:
                    prints(255,255,0,e)
                    prints(255,0,0,'Vui lòng cấu hình trước khi chạy')
                try:
                    for cookie in list_cookies:
                        main_bumx_for_account(authorization,cookie,config['list_type_job'],config['SO_NV'],config['delay1'],config['delay2'])
                except Exception as e: 
                    prints(5,255,0,f'Lỗi khi chạy tool: {e}')



