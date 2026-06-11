#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
系统内存清理工具
用于清理Windows系统内存，释放不必要的内存占用
"""

import os
import sys
import psutil
import ctypes
import subprocess
from typing import Dict, List
import argparse
from datetime import datetime
import time

class MemoryCleaner:
    """系统内存清理工具类"""
    
    def __init__(self, verbose=False):
        """
        初始化内存清理工具
        
        Args:
            verbose: 是否输出详细信息
        """
        self.verbose = verbose
        self.is_admin = self._check_admin()
    
    @staticmethod
    def _check_admin() -> bool:
        """检查是否有管理员权限"""
        try:
            return ctypes.windll.shell.IsUserAnAdmin()
        except:
            return False
    
    @staticmethod
    def _format_size(size: int) -> str:
        """
        格式化内存大小
        
        Args:
            size: 字节数
            
        Returns:
            str: 格式化后的大小
        """
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024:
                return f"{size:.2f}{unit}"
            size /= 1024
        return f"{size:.2f}TB"
    
    def get_memory_info(self) -> Dict:
        """
        获取当前内存信息
        
        Returns:
            Dict: 包含内存信息的字典
        """
        try:
            virtual_memory = psutil.virtual_memory()
            swap_memory = psutil.swap_memory()
            
            return {
                'total': virtual_memory.total,
                'used': virtual_memory.used,
                'available': virtual_memory.available,
                'percent': virtual_memory.percent,
                'active': virtual_memory.active,
                'inactive': virtual_memory.inactive,
                'buffers': virtual_memory.buffers,
                'cached': virtual_memory.cached,
                'swap_total': swap_memory.total,
                'swap_used': swap_memory.used,
                'swap_free': swap_memory.free,
                'swap_percent': swap_memory.percent,
            }
        except Exception as e:
            print(f"获取内存信息失败: {e}")
            return {}
    
    def display_memory_info(self) -> None:
        """显示当前内存信息"""
        print("=" * 70)
        print("系统内存状态")
        print("=" * 70)
        print()
        
        info = self.get_memory_info()
        
        if not info:
            return
        
        print(f"📊 物理内存:")
        print(f"   总计:   {self._format_size(info['total'])}")
        print(f"   已用:   {self._format_size(info['used'])} ({info['percent']:.1f}%)")
        print(f"   可用:   {self._format_size(info['available'])}")
        print(f"   活跃:   {self._format_size(info['active'])}")
        print(f"   缓存:   {self._format_size(info['cached'])}")
        print()
        
        print(f"💾 虚拟内存 (页面文件):")
        print(f"   总计:   {self._format_size(info['swap_total'])}")
        print(f"   已用:   {self._format_size(info['swap_used'])} ({info['swap_percent']:.1f}%)")
        print(f"   可用:   {self._format_size(info['swap_free'])}")
        print()
        
        # 内存使用情况视图
        usage_percent = info['percent']
        bar_length = 50
        filled = int(bar_length * usage_percent / 100)
        bar = "█" * filled + "░" * (bar_length - filled)
        print(f"📈 使用率: [{bar}] {usage_percent:.1f}%")
        print()
    
    def clean_memory(self) -> Dict:
        """
        清理系统内存
        
        Returns:
            Dict: 清理前后的信息
        """
        print("=" * 70)
        print("系统内存清理")
        print("=" * 70)
        print()
        
        if not self.is_admin:
            print("⚠️  警告: 需要管理员权限以获得最佳清理效果")
            print()
        
        # 获取清理前的内存信息
        before = self.get_memory_info()
        print("🔍 清理前的内存状态:")
        print(f"   已用: {self._format_size(before['used'])} ({before['percent']:.1f}%)")
        print(f"   可用: {self._format_size(before['available'])}")
        print()
        
        # 执行清理操作
        print("⏳ 正在清理...")
        print()
        
        steps_completed = 0
        
        # 1. 清理不必要的进程
        print("  [1/4] 关闭不必要的应用...")
        closed = self._close_unnecessary_apps()
        print(f"        已关闭 {closed} 个应用")
        steps_completed += 1
        time.sleep(1)
        
        # 2. 清理页面缓存
        print("  [2/4] 清理系统缓存...")
        if self.is_admin:
            try:
                subprocess.run(['ipconfig', '/flushdns'], 
                             capture_output=True, check=True)
                print("        DNS缓存已清理")
            except:
                print("        DNS缓存清理失败")
        steps_completed += 1
        time.sleep(1)
        
        # 3. 清理回收站
        print("  [3/4] 清理回收站...")
        emptied = self._empty_recycle_bin()
        if emptied:
            print("        回收站已清理")
        steps_completed += 1
        time.sleep(1)
        
        # 4. 强制垃圾回收
        print("  [4/4] 执行内存优化...")
        import gc
        gc.collect()
        print("        垃圾回收完成")
        steps_completed += 1
        print()
        
        # 获取清理后的内存信息
        time.sleep(2)
        after = self.get_memory_info()
        
        print("✅ 清理后的内存状态:")
        print(f"   已用: {self._format_size(after['used'])} ({after['percent']:.1f}%)")
        print(f"   可用: {self._format_size(after['available'])}")
        print()
        
        # 计算释放的内存
        freed_memory = before['used'] - after['used']
        freed_percent = before['percent'] - after['percent']
        
        print("=" * 70)
        print("📊 清理结果:")
        print(f"   释放内存: {self._format_size(freed_memory)} ({freed_percent:+.1f}%)")
        print(f"   完成度: {steps_completed}/4 步骤")
        print("=" * 70)
        print()
        
        return {
            'before': before,
            'after': after,
            'freed_memory': freed_memory,
            'freed_percent': freed_percent
        }
    
    def _close_unnecessary_apps(self) -> int:
        """
        关闭不必要的应用（可选操作）
        
        Returns:
            int: 关闭的应用数
        """
        unnecessary_processes = [
            'OneDrive.exe',      # OneDrive
            'Skype.exe',         # Skype
            'Teams.exe',         # Microsoft Teams
            'SlackNotificationDaemon.exe',  # Slack
        ]
        
        closed_count = 0
        
        for process_name in unnecessary_processes:
            try:
                for proc in psutil.process_iter(['pid', 'name']):
                    if proc.info['name'].lower() == process_name.lower():
                        if self.verbose:
                            print(f"        关闭: {process_name}")
                        proc.terminate()
                        closed_count += 1
            except:
                pass
        
        return closed_count
    
    @staticmethod
    def _empty_recycle_bin() -> bool:
        """
        清空回收站
        
        Returns:
            bool: 是否成功
        """
        try:
            import ctypes
            # SHEmptyRecycleBin 参数: 窗口句柄=None, 驱动器=None, 标志=0
            result = ctypes.windll.shell32.SHEmptyRecycleBinW(None, None, 0)
            return result == 1
        except:
            return False
    
    def optimize_memory_usage(self) -> None:
        """优化系统内存使用"""
        print("=" * 70)
        print("系统内存优化建议")
        print("=" * 70)
        print()
        
        info = self.get_memory_info()
        
        if not info:
            return
        
        print("🔧 优化建议:")
        print()
        
        # 分析内存使用
        if info['percent'] > 80:
            print("  ⚠️  警告: 内存使用率过高 (>80%)")
            print("     建议:")
            print("     - 关闭不使用的应用")
            print("     - 检查后台进程")
            print("     - 考虑增加物理内存")
        elif info['percent'] > 60:
            print("  ⚠️  注意: 内存使用率较高 (60-80%)")
            print("     建议:")
            print("     - 定期清理内存")
            print("     - 关闭不必要的后台服务")
        else:
            print("  ✅ 内存使用正常 (<60%)")
        
        print()
        print("💡 内存管理最佳实践:")
        print("  1. 定期重启计算机")
        print("  2. 关闭自启应用程序")
        print("  3. 检查后台运行的服务")
        print("  4. 定期清理临时文件")
        print("  5. 监控病毒和恶意软件")
        print()
        
        # 显示占用内存最多的进程
        print("📈 占用内存最多的 10 个进程:")
        print()
        
        try:
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'memory_info']):
                try:
                    processes.append((
                        proc.info['name'],
                        proc.info['memory_info'].rss
                    ))
                except:
                    pass
            
            # 按内存使用排序，取前10个
            top_processes = sorted(processes, key=lambda x: x[1], reverse=True)[:10]
            
            for i, (name, mem) in enumerate(top_processes, 1):
                percent = (mem / info['total']) * 100
                print(f"  {i:2d}. {name:30s} {self._format_size(mem):>10s} ({percent:5.2f}%)")
        
        except Exception as e:
            if self.verbose:
                print(f"  获取进程信息失败: {e}")
        
        print()
        print("=" * 70)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='系统内存清理工具 - 清理和优化Windows系统内存',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  # 显示内存信息
  python memory_cleaner.py --info
  
  # 清理内存（推荐）
  python memory_cleaner.py --clean
  
  # 显示内存优化建议
  python memory_cleaner.py --optimize
  
  # 详细输出
  python memory_cleaner.py --clean --verbose
  
  # 完整操作
  python memory_cleaner.py --info --clean --optimize
        '''
    )
    
    parser.add_argument(
        '--info',
        action='store_true',
        help='显示当前内存信息'
    )
    parser.add_argument(
        '--clean',
        action='store_true',
        help='清理系统内存'
    )
    parser.add_argument(
        '--optimize',
        action='store_true',
        help='显示内存优化建议'
    )
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='详细输出模式'
    )
    
    args = parser.parse_args()
    
    # 如果没有指定参数，默认显示信息和优化建议
    if not (args.info or args.clean or args.optimize):
        args.info = True
        args.optimize = True
    
    try:
        cleaner = MemoryCleaner(verbose=args.verbose)
        
        if args.info:
            cleaner.display_memory_info()
        
        if args.clean:
            cleaner.clean_memory()
        
        if args.optimize:
            cleaner.optimize_memory_usage()
    
    except KeyboardInterrupt:
        print("\n\n⛔ 操作已中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
