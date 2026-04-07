# CydiaRepo Explorer & Downloader 🚀

[简体中文](#简体中文) | [English](#english) | [日本語](#日本語) | [한국어](#한국어)

---

## 简体中文

### 简介
**CydiaRepo Explorer & Downloader** 是一款轻量级的 Python 工具，旨在帮助用户高效地探索并获取 Cydia 软件源中的 `.deb` 插件包。它解决了在电脑端批量备份或获取越狱资源不便的问题。

> **注意**：本工具仅负责资源的**探测与下载**。出于安全性考虑，**不提供自动安装功能**。下载后的文件建议通过 Filza、本地 APT 软件源或手动执行 `dpkg` 安装脚本。

### 核心功能
* 🌐 **多语言支持**：内置 9 种语言，支持 `/lang` 指令动态切换。
* 🔍 **智能筛选**：支持通过关键词快速检索源内插件。
* 📦 **批量获取**：支持 `/all` 指令一键下载当前列表下的所有资源。
* 🛡️ **文件保护**：自动清理非法文件名字符，确保在各平台（Windows/macOS/Linux）兼容。
* 📊 **实时进度**：直观的下载进度条、速度显示及本地文件检测（跳过已存在文件）。

### 使用方法
1. **运行程序**：`python Deb_Download.py`
2. **输入指令**：
   - `/lang` : 切换界面语言。
   - `关键词` : 直接输入搜索插件。
   - `/数字` : 下载对应序号的包（例：`/5`）。
   - `/all` : 下载当前显示的全部包。

---

## English

### Introduction
**CydiaRepo Explorer & Downloader** is a lightweight Python utility designed to explore and fetch `.deb` packages from Cydia repositories efficiently.

> **Disclaimer**: This tool is for **exploration and downloading only**. For device safety, **no automatic installation is provided**. Users should install the downloaded files manually via Filza, local APT servers, or `dpkg` scripts.

### Key Features
* 🌐 **Multi-language**: Supports 9 languages via the `/lang` command.
* 🔍 **Keyword Search**: Filter packages by name or description.
* 📦 **Bulk Download**: Use `/all` to download all listed items at once.
* 📊 **Progress Tracker**: Real-time speed and progress bar display.

---

## 日本語

### 概要
**CydiaRepo Explorer & Downloader** は、Cydia リポジトリから `.deb` パッケージを効率的に検索・取得するための軽量な Python ツールです。

> **注記**：本ツールは**リソースの取得のみ**を目的としています。デバイスの安全性を考慮し、**自動インストール機能は含まれていません**。インストールは Filza やローカルリポジトリ経由で行ってください。

---

## 한국어

### 개요
Cydia 저장소에서 `.deb` 패키지를 효율적으로 탐색하고 다운로드할 수 있는 가벼운 Python 도구입니다. 리소스 확보 전용이며, 장치 안전을 위해 자동 설치 기능은 제공하지 않습니다.

---

---

## ⚙️ Requirements / 环境要求

* **Python 3.x** (Recommended) or Python 2.7
* No external dependencies required (Uses standard libraries only).
* Compatible with Windows, macOS, and Linux.

## 📂 Project Structure

- `Deb_Download.py`: Main script.
- `downloads/`: Default directory for downloaded `.deb` files (Generated automatically).

## 📜 License
This project is licensed under the MIT License.
