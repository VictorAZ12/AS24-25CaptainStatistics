#!/usr/bin/env python3
"""
A-SOUL 生日会舰长数据分析主程序
"""

import sys
import os
import argparse
from datetime import datetime

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data_loader import DataLoader
from basic_analysis import BasicAnalysis
from loyalty_analysis import LoyaltyAnalysis
from cross_streamer_analysis import CrossStreamerAnalysis
from visualization import Visualization
from report_generator import ReportGenerator

def print_banner():
    """打印程序横幅"""
    banner = """
    ╔══════════════════════════════════════════════════════════╗
    ║     A-SOUL 生日会舰长数据分析系统 v1.0                    ║
    ║     Birthday Captain Data Analysis System                 ║
    ╚══════════════════════════════════════════════════════════╝
    """
    print(banner)

def run_quick_analysis():
    """运行快速分析（不生成图表）"""
    print("\n正在进行快速数据分析...")
    print("=" * 60)
    
    # 加载数据
    loader = DataLoader()
    data = loader.load_all_data()
    
    # 基础统计
    print("\n📊 基础统计信息")
    print("-" * 40)
    summary = loader.get_summary_stats(data)
    print(summary.to_string(index=False))
    
    # 忠诚度分析
    print("\n💝 用户忠诚度分析")
    print("-" * 40)
    loyalty_analyzer = LoyaltyAnalysis(data)
    retention = loyalty_analyzer.calculate_retention_rate()
    print(retention[['主播', '续航率(%)', '新增率(%)', '流失率(%)']].to_string(index=False))
    
    # 跨主播分析
    print("\n🔄 跨主播支持分析")
    print("-" * 40)
    cross_analyzer = CrossStreamerAnalysis(data)
    for year in [2024, 2025]:
        venn_data = cross_analyzer.get_venn_diagram_data(year)
        print(f"\n{year}年:")
        print(f"  全员推: {venn_data['嘉然∩乃琳∩贝拉']} 人")
        print(f"  嘉然+乃琳: {venn_data['嘉然∩乃琳']} 人")
        print(f"  嘉然+贝拉: {venn_data['嘉然∩贝拉']} 人")
        print(f"  乃琳+贝拉: {venn_data['乃琳∩贝拉']} 人")

def run_full_analysis():
    """运行完整分析（生成报告和图表）"""
    print("\n正在生成完整分析报告...")
    print("=" * 60)
    
    generator = ReportGenerator()
    report_path = generator.generate_full_report()
    
    print("\n" + "=" * 60)
    print("✅ 分析完成！")
    print(f"📄 报告位置: {report_path}")
    print(f"📁 输出目录: {os.path.abspath(generator.output_dir)}")
    
    return report_path

def run_custom_analysis(analysis_type):
    """运行自定义分析"""
    loader = DataLoader()
    data = loader.load_all_data()
    
    if analysis_type == "basic":
        print("\n执行基础分析...")
        analyzer = BasicAnalysis(data)
        
        # 年度对比
        comparison = analyzer.get_yearly_comparison()
        print("\n年度对比分析:")
        print(comparison.to_string(index=False))
        
        # TOP支持者
        top_supporters = analyzer.get_top_supporters(10)
        for streamer, supporters in top_supporters.items():
            print(f"\n{streamer}的TOP10支持者:")
            if not supporters.empty:
                print(supporters.to_string(index=False))
    
    elif analysis_type == "loyalty":
        print("\n执行忠诚度分析...")
        analyzer = LoyaltyAnalysis(data)
        
        # 等级转换分析
        transitions = analyzer.analyze_guard_level_transition()
        for streamer, trans_data in transitions.items():
            print(f"\n{streamer}的舰长等级转换矩阵:")
            print(trans_data['matrix'])
            print(f"变化统计: {trans_data['summary']}")
        
        # 用户迁移
        migration = analyzer.analyze_user_migration()
        if migration['主播间迁移']:
            print("\n用户迁移情况:")
            import pandas as pd
            migration_df = pd.DataFrame(migration['主播间迁移'])
            print(migration_df.to_string(index=False))
    
    elif analysis_type == "cross":
        print("\n执行跨主播分析...")
        analyzer = CrossStreamerAnalysis(data)
        
        # 独特支持模式
        patterns = analyzer.analyze_exclusive_patterns()
        print("\n独特支持模式:")
        print(patterns.to_string(index=False))
        
        # 超级粉丝
        super_fans = analyzer.find_super_fans()
        print("\n超级粉丝TOP20:")
        if not super_fans.empty:
            print(super_fans.head(20)[['Name', '支持主播数', '活跃年数', '平均等级', '超级粉丝得分']].to_string(index=False))

def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='A-SOUL 生日会舰长数据分析系统',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python main.py              # 运行完整分析（默认）
  python main.py --quick      # 快速分析（仅显示统计）
  python main.py --type basic # 运行基础分析
  python main.py --type loyalty # 运行忠诚度分析
  python main.py --type cross # 运行跨主播分析
        """
    )
    
    parser.add_argument('--quick', '-q', action='store_true',
                      help='快速分析模式（不生成图表）')
    parser.add_argument('--type', '-t', choices=['basic', 'loyalty', 'cross'],
                      help='指定分析类型')
    parser.add_argument('--output', '-o', default='output',
                      help='指定输出目录（默认: output）')
    
    args = parser.parse_args()
    
    # 打印横幅
    print_banner()
    
    # 记录开始时间
    start_time = datetime.now()
    
    try:
        if args.quick:
            # 快速分析模式
            run_quick_analysis()
        elif args.type:
            # 自定义分析类型
            run_custom_analysis(args.type)
        else:
            # 完整分析（默认）
            run_full_analysis()
        
        # 计算运行时间
        elapsed_time = datetime.now() - start_time
        print(f"\n⏱️  运行时间: {elapsed_time.total_seconds():.2f} 秒")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  分析被用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 发生错误: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()