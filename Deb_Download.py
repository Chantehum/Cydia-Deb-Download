#! /usr/bin/env python
# -*- coding: utf-8 -*-

'''
说明：该模块自动下载cydia下的所有deb包
支持功能：
- 检测本地有对应deb文件则跳过下载
- 输入"/数字"下载对应软件包
- 输入"/all"下载所有软件包
- 输入"关键词"筛选软件包
- 输入"/undo"重新列出所有软件包
- 输入"/lang"切换语言
'''

import os
import sys
import ssl
import bz2
import gzip
import lzma
import re
import time

# --- 多语言配置 ---
LANG_DICT = {
    '1': {
        'name': '简体中文',
        'usage': '用法: python down_cydia.py [URL]',
        'input_url': '请输入Cydia源URL(无需http前缀): ',
        'try_access': '尝试访问: ',
        'found_pkg': '成功找到 Packages 文件: ',
        'err_no_pkg': '错误：无法找到任何 Packages 文件',
        'err_decode': '错误：无法解码 Packages 文件内容',
        'err_parse': '错误：解析 Packages 文件失败',
        'warn_no_filename': '警告：包 {} 缺少 Filename 字段',
        'header_idx': '序号', 'header_status': '状态', 'header_name': '包名',
        'status_exist': '已存在', 'status_wait': '待下载',
        'show_summary': '显示 {}-{} / 总共 {} 个包',
        'more_tip': "输入 '/more' 显示更多",
        'cmd_title': '命令说明:',
        'cmd_num': '/数字 - 下载对应序号的软件包',
        'cmd_all': '/all - 下载所有列出的软件包',
        'cmd_more': '/more - 显示更多软件包',
        'cmd_undo': '/undo - 取消筛选，显示所有软件包',
        'cmd_lang': '/lang - 切换语言 (Switch Language)',
        'cmd_kw': '关键词 - 按关键词筛选软件包',
        'cmd_exit': '/exit - 退出程序',
        'input_cmd': '请输入命令: ',
        'exit_msg': '正在退出...',
        'undo_msg': '已取消筛选，显示所有软件包',
        'more_end': '已显示所有软件包',
        'confirm_all': '确认下载所有 {} 个包? (y/N): ',
        'dl_start': '开始下载: ',
        'dl_src': '来源: ',
        'dl_success': '下载成功: ',
        'dl_fail': '下载失败: ',
        'dl_retry': '尝试使用备用文件名: ',
        'dl_finish': '\n下载完成! 成功: {}, 失败: {}',
        'save_path': '文件保存在: ',
        'err_idx': '错误：序号 {} 超出范围',
        'filter_found': "找到 {} 个匹配 '{}' 的软件包",
        'filter_none': "没有找到匹配 '{}' 的软件包",
        'lang_select': '请选择语言 / Select Language:'
    },
    '2': {
        'name': 'English',
        'usage': 'Usage: python down_cydia.py [URL]',
        'input_url': 'Please enter Cydia source URL (without http): ',
        'try_access': 'Trying to access: ',
        'found_pkg': 'Successfully found Packages file: ',
        'err_no_pkg': 'Error: Could not find any Packages file',
        'err_decode': 'Error: Could not decode Packages content',
        'err_parse': 'Error: Failed to parse Packages information',
        'warn_no_filename': 'Warning: Package {} missing Filename field',
        'header_idx': 'ID', 'header_status': 'Status', 'header_name': 'Package Name',
        'status_exist': 'Exists', 'status_wait': 'Pending',
        'show_summary': 'Showing {}-{} / Total {} packages',
        'more_tip': "Enter '/more' for more",
        'cmd_title': 'Command Instructions:',
        'cmd_num': '/Number - Download specific package',
        'cmd_all': '/all - Download all listed packages',
        'cmd_more': '/more - Show more packages',
        'cmd_undo': '/undo - Clear filter, show all',
        'cmd_lang': '/lang - Switch Language',
        'cmd_kw': 'Keyword - Filter packages by name',
        'cmd_exit': '/exit - Exit program',
        'input_cmd': 'Please enter command: ',
        'exit_msg': 'Exiting...',
        'undo_msg': 'Filter cleared, showing all packages.',
        'more_end': 'All packages displayed.',
        'confirm_all': 'Confirm download all {} packages? (y/N): ',
        'dl_start': 'Starting download: ',
        'dl_src': 'Source: ',
        'dl_success': 'Download Success: ',
        'dl_fail': 'Download Failed: ',
        'dl_retry': 'Trying fallback filename: ',
        'dl_finish': '\nDone! Success: {}, Failed: {}',
        'save_path': 'Files saved at: ',
        'err_idx': 'Error: Index {} out of range',
        'filter_found': "Found {} packages matching '{}'",
        'filter_none': "No packages found matching '{}'",
        'lang_select': 'Select Language:'
    },
    '3': {
        'name': '日本語',
        'usage': '使用法: python down_cydia.py [URL]',
        'input_url': 'CydiaソースのURLを入力してください: ',
        'try_access': 'アクセス中: ',
        'found_pkg': 'Packagesファイルを検出: ',
        'err_no_pkg': 'エラー：Packagesファイルが見つかりません',
        'err_decode': 'エラー：ファイルをデコードできません',
        'err_parse': 'エラー：解析に失敗しました',
        'warn_no_filename': '警告：パッケージ {} に Filename がありません',
        'header_idx': '番号', 'header_status': '状態', 'header_name': '名前',
        'status_exist': '存在', 'status_wait': '未取得',
        'show_summary': '{}-{} 表示中 / 全 {} 件',
        'more_tip': "'/more' でさらに表示",
        'cmd_title': 'コマンド説明:',
        'cmd_num': '/数字 - 指定の番号をダウンロード',
        'cmd_all': '/all - 全てダウンロード',
        'cmd_more': '/more - もっと見る',
        'cmd_undo': '/undo - フィルター解除',
        'cmd_lang': '/lang - 言語切替',
        'cmd_kw': 'キーワード - 検索',
        'cmd_exit': '/exit - 終了',
        'input_cmd': 'コマンドを入力: ',
        'confirm_all': '全 {} 件をダウンロードしますか？ (y/N): ',
        'dl_finish': '\n完了! 成功: {}, 失敗: {}',
        'filter_found': "'{}' に一致するパッケージが {} 件見つかりました"
    },
    '4': {
        'name': '한국어',
        'usage': '사용법: python down_cydia.py [URL]',
        'input_url': 'Cydia 소스 URL을 입력하세요: ',
        'try_access': '접속 시도 중: ',
        'found_pkg': 'Packages 파일을 찾았습니다: ',
        'err_no_pkg': '오류: Packages 파일을 찾을 수 없습니다',
        'header_idx': '번호', 'header_status': '상태', 'header_name': '패키지명',
        'status_exist': '존재함', 'status_wait': '대기중',
        'show_summary': '{}-{} 표시 중 / 총 {} 개',
        'cmd_title': '명령어 안내:',
        'cmd_num': '/숫자 - 해당 번호 다운로드',
        'cmd_all': '/all - 모두 다운로드',
        'cmd_lang': '/lang - 언어 변경',
        'input_cmd': '명령어를 입력하세요: ',
        'dl_finish': '\n다운로드 완료! 성공: {}, 실패: {}'
    },
    '5': {
        'name': 'Français',
        'usage': 'Utilisation: python down_cydia.py [URL]',
        'input_url': 'Entrez l’URL de la source Cydia: ',
        'header_idx': 'ID', 'header_status': 'État', 'header_name': 'Nom',
        'status_exist': 'Existe', 'status_wait': 'En attente',
        'cmd_title': 'Instructions:',
        'cmd_lang': '/lang - Changer de langue',
        'input_cmd': 'Entrez une commande: ',
        'dl_finish': '\nTéléchargement terminé! Succès: {}, Échec: {}'
    },
    '6': {
        'name': 'Deutsch',
        'usage': 'Verwendung: python down_cydia.py [URL]',
        'input_url': 'Geben Sie die Cydia-Quell-URL ein: ',
        'header_idx': 'ID', 'header_status': 'Status', 'header_name': 'Paketname',
        'status_exist': 'Vorhanden', 'status_wait': 'Ausstehend',
        'cmd_title': 'Befehlsübersicht:',
        'cmd_lang': '/lang - Sprache ändern',
        'input_cmd': 'Befehl eingeben: ',
        'dl_finish': '\nDownload abgeschlossen! Erfolgreich: {}, Fehlgeschlagen: {}'
    },
    '7': {
        'name': 'Español',
        'usage': 'Uso: python down_cydia.py [URL]',
        'input_url': 'Ingrese la URL de la fuente Cydia: ',
        'header_idx': 'ID', 'header_status': 'Estado', 'header_name': 'Paquete',
        'status_exist': 'Existe', 'status_wait': 'Pendiente',
        'cmd_title': 'Instrucciones:',
        'cmd_lang': '/lang - Cambiar idioma',
        'input_cmd': 'Ingrese comando: ',
        'dl_finish': '\nDescarga completada! Éxito: {}, Error: {}'
    },
    '8': {
        'name': 'Русский',
        'usage': 'Использование: python down_cydia.py [URL]',
        'input_url': 'Введите URL источника Cydia: ',
        'header_idx': '№', 'header_status': 'Статус', 'header_name': 'Имя пакета',
        'status_exist': 'Есть', 'status_wait': 'Ожидание',
        'cmd_title': 'Инструкции:',
        'cmd_lang': '/lang - Сменить язык',
        'input_cmd': 'Введите команду: ',
        'dl_finish': '\nЗагрузка завершена! Успешно: {}, Ошибка: {}'
    },
    '9': {
        'name': '繁體中文',
        'usage': '用法: python down_cydia.py [URL]',
        'input_url': '請輸入Cydia源URL(無需http前綴): ',
        'header_idx': '序號', 'header_status': '狀態', 'header_name': '包名',
        'status_exist': '已存在', 'status_wait': '待下載',
        'cmd_title': '命令說明:',
        'cmd_lang': '/lang - 切換語言',
        'input_cmd': '請輸入命令: ',
        'dl_finish': '\n下載完成! 成功: {}, 失敗: {}'
    }
}

# 全局语言配置（默认为简体中文）
CUR_LANG = '1'

def T(key):
    """翻译工具函数"""
    # 优先从当前语言取，取不到则回退到英文(2)，再取不到返回Key本身
    return LANG_DICT.get(CUR_LANG, {}).get(key) or LANG_DICT['2'].get(key, key)

def select_language():
    """选择语言界面"""
    global CUR_LANG
    print("\n" + "="*30)
    for k, v in sorted(LANG_DICT.items()):
        print(f"{k}. {v['name']}")
    print("="*30)
    choice = input("Select Language (1-9): ").strip()
    if choice in LANG_DICT:
        CUR_LANG = choice

# --- 原有逻辑代码（整合翻译） ---

ssl._create_default_https_context = ssl._create_unverified_context

if sys.version_info[0] == 2:
    import urllib2 as urllib_
    import urllib as urllib_parse
elif sys.version_info[0] == 3:
    import urllib.request as urllib_
    import urllib.parse as urllib_parse


class DownloadProgress:
    def __init__(self):
        self.start_time = time.time()
        self.last_print_time = self.start_time
        self.last_downloaded = 0
        self.downloaded = 0
        self.total_size = 0
        self.download_speed = 0
        
    def update(self, downloaded, total_size):
        self.downloaded = downloaded
        self.total_size = total_size
        current_time = time.time()
        time_diff = current_time - self.last_print_time
        if time_diff >= 1.0:
            self.download_speed = (self.downloaded - self.last_downloaded) / time_diff
            self.last_downloaded = self.downloaded
            self.last_print_time = current_time
            self.display_progress()
    
    def display_progress(self):
        if self.total_size > 0:
            percent = (self.downloaded / self.total_size) * 100
            downloaded_mb = self.downloaded / (1024 * 1024)
            total_mb = self.total_size / (1024 * 1024)
            speed_str = f"{self.download_speed / (1024 * 1024):.2f} MB/s" if self.download_speed > 1024*1024 else f"{self.download_speed / 1024:.2f} KB/s"
            bar_length = 30
            filled_length = int(bar_length * self.downloaded / self.total_size)
            bar = '█' * filled_length + '-' * (bar_length - filled_length)
            sys.stdout.write(f"\r[{bar}] {percent:.1f}% | {downloaded_mb:.2f}/{total_mb:.2f} MB | {speed_str}")
            sys.stdout.flush()
        else:
            sys.stdout.write(f"\rDownloaded: {self.downloaded / (1024 * 1024):.2f} MB")
            sys.stdout.flush()
    
    def finish(self):
        total_time = time.time() - self.start_time
        if self.total_size > 0:
            sys.stdout.write("\r" + " " * 80 + "\r")
            sys.stdout.flush()

def RequestWithDefProxy(url):
    try:
        headers = {'User-Agent': 'Telesphoreo APT-HTTP/1.0.592', "Content-Length": 0}
        req = urllib_.Request(url, headers=headers)
        res = urllib_.urlopen(req)
        return res.read()
    except Exception as e:
        print(f"Error: {e}")
        return None

def download_with_progress(url, filepath):
    try:
        headers = {'User-Agent': 'Telesphoreo APT-HTTP/1.0.592'}
        req = urllib_.Request(url, headers=headers)
        response = urllib_.urlopen(req)
        total_size = int(response.headers.get('content-length', 0))
        progress = DownloadProgress()
        downloaded = 0
        with open(filepath, 'wb') as f:
            while True:
                buffer = response.read(1024 * 8)
                if not buffer: break
                downloaded += len(buffer)
                f.write(buffer)
                progress.update(downloaded, total_size)
        progress.finish()
        return True
    except Exception as e:
        print(f"\n{T('dl_fail')} {e}")
        return False

def sanitize_filename(filename):
    return re.sub(r'[<>:"/\\|?*]', '_', filename)

def encode_url(url):
    parsed = urllib_parse.urlparse(url)
    return urllib_parse.urlunparse((parsed.scheme, parsed.netloc, urllib_parse.quote(parsed.path), parsed.params, parsed.query, parsed.fragment))

def display_packages(packages, download_dir, start_index=0, count=20):
    print(f"\n{T('header_idx'):<6} {T('header_status'):<8} {T('header_name')}")
    print("-" * 60)
    end_index = min(start_index + count, len(packages))
    for i in range(start_index, end_index):
        package = packages[i]
        filepath = os.path.join(download_dir, package['__filename__'])
        status = T('status_exist') if os.path.exists(filepath) else T('status_wait')
        print(f"{i:<6} {status:<8} {package['__filename__']}")
    print("-" * 60)
    print(T('show_summary').format(start_index + 1, end_index, len(packages)))
    if end_index < len(packages): print(T('more_tip'))

def download_selected_packages(selected_packages, download_dir):
    success_count = fail_count = 0
    for package in selected_packages:
        filename = package['__filename__']
        fileurl = encode_url(package['__fileurl__'])
        print(f"\n{T('dl_start')}{filename}\n{T('dl_src')}{fileurl}")
        filepath = os.path.join(download_dir, filename)
        if os.path.exists(filepath):
            print(f"{T('status_exist')}: {filename}")
            success_count += 1
            continue
        if download_with_progress(fileurl, filepath):
            print(f"{T('dl_success')}{filepath}")
            success_count += 1
        else:
            fail_count += 1
    return success_count, fail_count

def down_cydia(baseurl, basedir='.'):
    if not os.path.exists(basedir): os.makedirs(basedir)
    if not baseurl.startswith('http'): baseurl = 'http://' + baseurl
    baseurl = baseurl.rstrip('/')
    
    packages_paths = ['', '/Packages.bz2', '/Packages.xz', '/Packages.gz', '/Packages', '/debs/Packages.bz2']
    packages_data = None
    for path in packages_paths:
        full_url = baseurl + path
        print(f"{T('try_access')}{full_url}")
        packages_data = RequestWithDefProxy(full_url)
        if packages_data:
            print(f"{T('found_pkg')}{path}")
            try:
                if path.endswith('.bz2'): packages_data = bz2.BZ2Decompressor().decompress(packages_data)
                elif path.endswith('.xz'): packages_data = lzma.decompress(packages_data)
                elif path.endswith('.gz'): packages_data = gzip.decompress(packages_data)
                break
            except: continue

    if not packages_data:
        print(T('err_no_pkg'))
        return

    try:
        packages_data = packages_data.decode('utf-8')
    except:
        print(T('err_decode'))
        return

    packages = []
    for package_data in packages_data.split('\n\n'):
        package = {}
        for item in package_data.split('\n'):
            i = item.find(':')
            if i > 0: package[item[:i].strip()] = item[i+1:].strip()
        if package:
            name = package.get('Name', package.get('Package', 'unknown'))
            version = package.get('Version', 'unknown')
            package['__filename__'] = sanitize_filename(f"{name}_{version}.deb")
            if 'Filename' in package:
                package['__fileurl__'] = baseurl + ('' if package['Filename'].startswith('/') else '/') + package['Filename']
                packages.append(package)

    download_dir = os.path.join(basedir, 'downloads')
    if not os.path.exists(download_dir): os.makedirs(download_dir)
    
    current_packages = packages
    start_index = 0
    while True:
        display_packages(current_packages, download_dir, start_index)
        print(f"\n{T('cmd_title')}")
        print(f"{T('cmd_num')}\n{T('cmd_all')}\n{T('cmd_more')}\n{T('cmd_undo')}\n{T('cmd_lang')}\n{T('cmd_kw')}\n{T('cmd_exit')}")
        
        user_input = input(f"\n{T('input_cmd')}").strip()
        
        if user_input.lower() == '/exit': break
        elif user_input.lower() == '/lang': select_language()
        elif user_input.lower() == '/undo':
            current_packages, start_index = packages, 0
            print(T('undo_msg'))
        elif user_input.lower() == '/more':
            if start_index + 20 < len(current_packages): start_index += 20
            else: print(T('more_end'))
        elif user_input.lower() == '/all':
            confirm = input(T('confirm_all').format(len(current_packages))).lower()
            if confirm in ['y', 'yes']:
                s, f = download_selected_packages(current_packages, download_dir)
                print(T('dl_finish').format(s, f))
        elif user_input.startswith('/') and user_input[1:].isdigit():
            idx = int(user_input[1:])
            if 0 <= idx < len(current_packages):
                s, f = download_selected_packages([current_packages[idx]], download_dir)
                print(T('dl_finish').format(s, f))
            else: print(T('err_idx').format(idx))
        elif user_input:
            filtered = [p for p in packages if user_input.lower() in str(p).lower()]
            if filtered:
                current_packages, start_index = filtered, 0
                print(T('filter_found').format(len(filtered), user_input))
            else: print(T('filter_none').format(user_input))

if __name__ == '__main__':
    select_language() # 启动先选语言
    if len(sys.argv) > 1:
        down_cydia(sys.argv[1])
    else:
        url_input = input(T('input_url')).strip()
        if url_input: down_cydia(url_input)
