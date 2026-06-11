#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
C盘清理工具
用于清理Windows系统中的临时文件、垃圾文件等
"""

import os
import shutil
import sys
from pathlib import Path
from typing import List, Tuple
import argparse
from datetime import datetime

class DiskCleaner:
    """C盘清理工具类"""
    
    def __init__(self, dry_run=True, verbose=False):
        """
        初始化清理工具
        
        Args:
            dry_run: 是否为模拟运行（不实际删除）
            verbose: 是否输出详细信息
        """
        self.dry_run = dry_run
        self.verbose = verbose
        self.total_size = 0
        self.deleted_count = 0
        self.error_count = 0
        
        # 定义要清理的路径
        self.cleanup_paths = self._get_cleanup_paths()
    
    def _get_cleanup_paths(self) -> List[Tuple[str, str]]:
        """
        获取要清理的路径列表
        
        Returns:
            List[Tuple[str, str]]: (路径, 描述) 的列表
        """
        paths = []
        
        # Windows临时文件目录
        temp_dir = os.environ.get('TEMP', 'C:\\Windows\\Temp')
        if os.path.exists(temp_dir):
            paths.append((temp_dir, "Windows临时文件夹"))
        
        # 用户临时文件目录
        user_temp = os.environ.get('TMP', '')
        if user_temp and os.path.exists(user_temp) and user_temp != temp_dir:
            paths.append((user_temp, "用户临时文件夹"))
        
        # Windows日志文件
        event_logs = "C:\\Windows\\System32\\winevt\\Logs"
        if os.path.exists(event_logs):
            paths.append((event_logs, "Windows事件日志"))
        
        # 回收站
        recyclebin = "C:\\$Recycle.bin"
        if os.path.exists(recyclebin):
            paths.append((recyclebin, "回收站"))
        
        # 系统日志
        system_logs = "C:\\Windows\\Logs"
        if os.path.exists(system_logs):
            paths.append((system_logs, "系统日志"))
        
        # 应用数据缓存
        appdata = os.environ.get('APPDATA', '')
        if appdata:
            cache_path = os.path.join(appdata, 'Local', 'Temp')
            if os.path.exists(cache_path):
                paths.append((cache_path, "应用数据临时文件"))
        
        return paths
    
    def _get_dir_size(self, path: str) -> int:
        """
        计算目录大小
        
        Args:
            path: 目录路径
            
        Returns:
            int: 字节数
        """
        try:
            total = 0
            for entry in os.scandir(path):
                if entry.is_file(follow_symlinks=False):
                    total += entry.stat().st_size
                elif entry.is_dir(follow_symlinks=False):
                    total += self._get_dir_size(entry.path)
            return total
        except (OSError, PermissionError):
            return 0
    
    def _format_size(self, size: int) -> str:
        """
        格式化文件大小
        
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
    
    def _clean_directory(self, path: str, description: str) -> Tuple[int, int]:
        """
        清理单个目录
        
        Args:
            path: 目录路径
            description: 目录描述
            
        Returns:
            Tuple[int, int]: (清理大小, 删除文件数)
        """
        if not os.path.exists(path):
            return 0, 0
        
        cleaned_size = 0
        deleted_count = 0
        
        try:
            for root, dirs, files in os.walk(path, topdown=False):
                # 删除文件
                for file in files:
                    file_path = os.path.join(root, file)
                    try:
                        if not self.dry_run:
                            file_size = os.path.getsize(file_path)
                            os.remove(file_path)
                            cleaned_size += file_size
                        else:
                            cleaned_size += os.path.getsize(file_path)
                        deleted_count += 1
                        
                        if self.verbose:
                            print(f"  删除: {file_path}")
                    except (OSError, PermissionError) as e:
                        self.error_count += 1
                        if self.verbose:
                            print(f"  [错误] 无法删除 {file_path}: {e}")
                
                # 删除空目录
                for dir_name in dirs:
                    dir_path = os.path.join(root, dir_name)
                    try:
                        if not os.listdir(dir_path):
                            if not self.dry_run:
                                os.rmdir(dir_path)
                            if self.verbose:
                                print(f"  删除空目录: {dir_path}")
                    except (OSError, PermissionError) as e:
                        if self.verbose:
                            print(f"  [错误] 无法删除目录 {dir_path}: {e}")
        
        except PermissionError:
            print(f"警告: 无法访问 {path}，请使用管理员权限运行")
        
        return cleaned_size, deleted_count
    
    def scan(self) -> None:
        """扫描要清理的文件"""
        print("=" * 60)
        print("C盘清理工具 - 扫描模式")
        print("=" * 60)
        print()
        
        total_size = 0
        total_files = 0
        
        for path, description in self.cleanup_paths:
            if os.path.exists(path):
                size = self._get_dir_size(path)
                print(f"📁 {description}")
                print(f"   路径: {path}")
                print(f"   大小: {self._format_size(size)}")
                print()
                total_size += size
                # 简单估计文件数
                try:
                    total_files += sum(len(files) for _, _, files in os.walk(path))
                except:
                    pass
        
        print("=" * 60)
        print(f"总计: {self._format_size(total_size)} ({total_files} 个文件)")
        print("=" * 60)
    
    def clean(self) -> None:
        """执行清理操作"""
        mode = "模拟模式（未实际删除）" if self.dry_run else "实际删除模式"
        
        print("=" * 60)
        print(f"C盘清理工具 - 清理模式 [{mode}]")
        print("=" * 60)
        print()
        
        start_time = datetime.now()
        
        for path, description in self.cleanup_paths:
            if os.path.exists(path):
                print(f"🧹 正在清理: {description}")
                print(f"   路径: {path}")
                
                size, count = self._clean_directory(path, description)
                self.total_size += size
                self.deleted_count += count
                
                print(f"   清理大小: {self._format_size(size)}")
                print(f"   删除文件: {count}")
                print()
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        print("=" * 60)
        print("清理完成！")
        print(f"总计清理: {self._format_size(self.total_size)}")
        print(f"删除文件: {self.deleted_count} 个")
        print(f"错误数: {self.error_count}")
        print(f"耗时: {duration:.2f} 秒")
        if self.dry_run:
            print("\n💡 提示: 这是模拟模式，实际未删除任何文件")
        print("=" * 60)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='C盘清理工具 - 清理Windows系统临时文件',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  # 扫描可清理文件
  python disk_cleaner.py --scan
  
  # 模拟清理（推荐首先运行）
  python disk_cleaner.py --dry-run
  
  # 实际清理（需要管理员权限）
  python disk_cleaner.py --clean
  
  # 详细输出
  python disk_cleaner.py --clean --verbose
        '''
    )
    
    parser.add_argument(
        '--scan',
        action='store_true',
        help='扫描模式：统计可清理文件大小'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='模拟运行：显示将清理的文件但不实际删除'
    )
    parser.add_argument(
        '--clean',
        action='store_true',
        help='实际清理模式（需要管理员权限）'
    )
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='详细输出模式'
    )
    
    args = parser.parse_args()
    
    # 如果没有指定任何参数，默认为模拟运行
    if not (args.scan or args.dry_run or args.clean):
        args.dry_run = True
    
    try:
        if args.scan:
            cleaner = DiskCleaner(dry_run=True, verbose=args.verbose)
            cleaner.scan()
        elif args.dry_run:
            cleaner = DiskCleaner(dry_run=True, verbose=args.verbose)
            cleaner.clean()
        elif args.clean:
            # 检查管理员权限
            if not _is_admin():
                print("⚠️  警告: 建议使用管理员权限运行以获得最佳效果")
                response = input("继续吗? (y/n): ")
                if response.lower() != 'y':
                    sys.exit(0)
            
            cleaner = DiskCleaner(dry_run=False, verbose=args.verbose)
            cleaner.clean()
    
    except KeyboardInterrupt:
        print("\n\n⛔ 清理已中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        sys.exit(1)


def _is_admin() -> bool:
    """检查是否有管理员权限"""
    try:
        import ctypes
        return ctypes.windll.shell.IsUserAnAdmin()
    except:
        return False


if __name__ == '__main__':
    main()
