import asyncio
import os
import sys
import json
from bleak import BleakClient, BleakScanner
from rich.live import Live
from rich.panel import Panel
from rich.console import Console
from rich.layout import Layout
from rich.text import Text
import time
from aiohttp import web

# Mi Band Heart Rate Service & Characteristic
HR_SERVICE = "0000180d-0000-1000-8000-00805f9b34fb"
HR_CHAR = "00002a37-0000-1000-8000-00805f9b34fb"

console = Console()

def get_resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)

class MiBandTUI:
    def __init__(self):
        self.hr = 0
        self.status = "初始化中..."
        self.device_name = ""
        self.is_connected = False
        self.last_update = time.time()
        self.port = 8888

    def generate_layout(self) -> Panel:
        # Pumping effect logic
        elapsed = time.time() - self.last_update
        heart_symbol = "❤️" if int(time.time() * 2) % 2 == 0 else "  "
        
        content = Text()
        content.append(f"\n{self.status}\n", style="bold yellow")
        content.append(f"裝置: {self.device_name}\n", style="dim")
        content.append(f"OBS 伺服器: http://localhost:{self.port}\n\n", style="bold green")
        
        # Big Heart Rate Number
        content.append(f" {heart_symbol} ", style="red")
        content.append(f"{self.hr:02d}", style="bold white underline")
        content.append(" BPM\n", style="bold red")
        
        ascii_heart = """
      ######  ######
    ##      ##      ##
    ##              ##
      ##          ##
        ##      ##
          ##  ##
            ##
        """
        content.append(ascii_heart, style="red")
        
        return Panel(
            content,
            title="[bold orange1]Mi Band HR - Terminal Pro[/bold orange1]",
            subtitle="[dim]按 Ctrl+C 退出 | OBS 讀取中...[/dim]",
            border_style="orange1",
            padding=(1, 2)
        )

async def start_server(tui):
    async def handle_hr(request):
        return web.json_response({"heartRate": tui.hr})

    async def handle_index(request):
        html_path = get_resource_path("ui.html")
        if os.path.exists(html_path):
            with open(html_path, "r", encoding="utf-8") as f:
                content = f.read()
            return web.Response(text=content, content_type='text/html')
        return web.Response(text=f"<h1>Mi Band HR</h1><p>Current HR: {tui.hr}</p>", content_type='text/html')

    app = web.Application()
    app.router.add_get('/hr', handle_hr)
    app.router.add_get('/', handle_index)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, 'localhost', tui.port)
    await site.start()
    return runner

async def run_tui():
    tui = MiBandTUI()
    server_runner = await start_server(tui)
    
    with Live(tui.generate_layout(), refresh_per_second=4, console=console) as live:
        tui.status = "正在搜尋手環..."
        live.update(tui.generate_layout())
        
        # Step 1: Filter by Service UUID (Most reliable)
        device = await BleakScanner.find_device_by_filter(
            lambda d, ad: any(HR_SERVICE.lower() in s.lower() for s in ad.service_uuids)
        )

        if not device:
            # Step 2: Fallback to specific names (Include "Xiaomi" and "Smart Band")
            devices = await BleakScanner.discover()
            for d in devices:
                name = d.name or ""
                # Broaden matching for different regions/generations
                if any(k in name for k in ["Mi Band", "Smart Band", "Xiaomi", "180d"]):
                    device = d
                    break

        if not device:
            tui.status = "錯誤: 未找到具備心跳功能的手環！\n請確認手環已開啟「藍牙廣播」或「心跳共享」"
            live.update(tui.generate_layout())
            return

        tui.device_name = device.name or "未知裝置"
        tui.status = "正在連線..."
        live.update(tui.generate_layout())

        def hr_handler(sender, data):
            tui.hr = data[1]
            tui.last_update = time.time()
            live.update(tui.generate_layout())

        try:
            async with BleakClient(device.address) as client:
                tui.is_connected = True
                tui.status = "已連線 (正在獲取服務列表...)"
                live.update(tui.generate_layout())
                
                # Check for HR Characteristic
                hr_char_obj = None
                for service in client.services:
                    for char in service.characteristics:
                        if char.uuid.lower() == HR_CHAR.lower():
                            hr_char_obj = char
                            break
                
                if not hr_char_obj:
                    # Debug: List all services
                    tui.status = "錯誤: 找不到心跳特性 (2a37)\n此裝置支援的服務有:"
                    debug_info = ""
                    for s in client.services:
                        debug_info += f"\n- Service: {s.uuid}"
                        for c in s.characteristics:
                            debug_info += f"\n  └─ Char: {c.uuid} ({','.join(c.properties)})"
                    
                    # Print to terminal directly since it's a lot of text
                    console.print(f"\n[bold red]偵錯資訊: {device.name}[/bold red]{debug_info}")
                    live.update(tui.generate_layout())
                    await asyncio.sleep(10)
                    return

                tui.status = "已連線 (數據同步中)"
                live.update(tui.generate_layout())
                await client.start_notify(HR_CHAR, hr_handler)
                
                while client.is_connected:
                    await asyncio.sleep(0.5)
                    live.update(tui.generate_layout())
        except Exception as e:
            if "No Bluetooth adapter found" in str(e):
                tui.status = "錯誤: 請在 Windows 設定中開啟藍牙！"
            else:
                tui.status = f"連線失敗: {str(e)}"
            live.update(tui.generate_layout())
            await asyncio.sleep(5)
        finally:
            await server_runner.cleanup()

if __name__ == "__main__":
    try:
        asyncio.run(run_tui())
    except KeyboardInterrupt:
        console.print("\n[bold yellow]已由用戶終止程式。[/bold yellow]")
    except Exception as e:
        console.print(f"\n[bold red]程式發生致命錯誤:[/bold red] {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        console.print("\n[dim]程式已結束。按 Enter 鍵退出...[/dim]")
        input()
