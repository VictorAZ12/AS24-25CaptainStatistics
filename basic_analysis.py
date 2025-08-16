import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
from data_loader import DataLoader

class BasicAnalysis:
    """基础统计分析类"""
    
    def __init__(self, data: Dict[str, Dict[int, pd.DataFrame]]):
        self.data = data
        self.streamers = ['嘉然', '乃琳', '贝拉']
        self.years = [2024, 2025]
        self.guard_level_names = {
            1: '总督',
            2: '提督',
            3: '舰长'
        }
        
    def get_guard_level_distribution(self) -> pd.DataFrame:
        """获取各主播各年份的舰长等级分布"""
        distribution = []
        
        for streamer in self.streamers:
            for year in self.years:
                if streamer in self.data and year in self.data[streamer]:
                    df = self.data[streamer][year]
                    
                    # 统计各等级数量
                    for level, name in self.guard_level_names.items():
                        count = len(df[df['Guard Level'] == level])
                        distribution.append({
                            '主播': streamer,
                            '年份': year,
                            '舰长等级': name,
                            '等级数值': level,
                            '数量': count,
                            '占比': count / len(df) * 100 if len(df) > 0 else 0
                        })
        
        return pd.DataFrame(distribution)
    
    def get_yearly_comparison(self) -> pd.DataFrame:
        """年度对比分析"""
        comparison = []
        
        for streamer in self.streamers:
            # 获取2024和2025年的数据
            data_2024 = self.data.get(streamer, {}).get(2024, pd.DataFrame())
            data_2025 = self.data.get(streamer, {}).get(2025, pd.DataFrame())
            
            if not data_2024.empty and not data_2025.empty:
                # 计算各等级的变化
                for level, name in self.guard_level_names.items():
                    count_2024 = len(data_2024[data_2024['Guard Level'] == level])
                    count_2025 = len(data_2025[data_2025['Guard Level'] == level])
                    
                    change = count_2025 - count_2024
                    change_rate = (change / count_2024 * 100) if count_2024 > 0 else (100 if count_2025 > 0 else 0)
                    
                    comparison.append({
                        '主播': streamer,
                        '舰长等级': name,
                        '2024年数量': count_2024,
                        '2025年数量': count_2025,
                        '变化量': change,
                        '变化率(%)': round(change_rate, 2)
                    })
                
                # 总计
                total_2024 = len(data_2024)
                total_2025 = len(data_2025)
                total_change = total_2025 - total_2024
                total_change_rate = (total_change / total_2024 * 100) if total_2024 > 0 else 0
                
                comparison.append({
                    '主播': streamer,
                    '舰长等级': '总计',
                    '2024年数量': total_2024,
                    '2025年数量': total_2025,
                    '变化量': total_change,
                    '变化率(%)': round(total_change_rate, 2)
                })
        
        return pd.DataFrame(comparison)
    
    def get_top_supporters(self, top_n: int = 10) -> Dict[str, pd.DataFrame]:
        """获取各主播的顶级支持者（总督）"""
        top_supporters = {}
        
        for streamer in self.streamers:
            supporters = []
            
            for year in self.years:
                if streamer in self.data and year in self.data[streamer]:
                    df = self.data[streamer][year]
                    # 筛选总督
                    admirals = df[df['Guard Level'] == 1][['UID', 'Name', 'Year']]
                    supporters.append(admirals)
            
            if supporters:
                # 合并并统计
                all_supporters = pd.concat(supporters, ignore_index=True)
                
                # 统计每个用户的支持年数
                support_summary = all_supporters.groupby(['UID', 'Name']).agg({
                    'Year': ['count', lambda x: list(x)]
                }).reset_index()
                
                support_summary.columns = ['UID', 'Name', '支持年数', '支持年份']
                support_summary = support_summary.sort_values('支持年数', ascending=False)
                
                top_supporters[streamer] = support_summary.head(top_n)
        
        return top_supporters
    
    def get_overall_statistics(self) -> Dict:
        """获取整体统计数据"""
        stats = {}
        
        # 总用户数
        all_uids = set()
        for streamer in self.streamers:
            for year in self.years:
                if streamer in self.data and year in self.data[streamer]:
                    all_uids.update(self.data[streamer][year]['UID'].unique())
        
        stats['总用户数'] = len(all_uids)
        
        # 各年份总舰长数
        for year in self.years:
            year_total = 0
            year_uids = set()
            
            for streamer in self.streamers:
                if streamer in self.data and year in self.data[streamer]:
                    year_total += len(self.data[streamer][year])
                    year_uids.update(self.data[streamer][year]['UID'].unique())
            
            stats[f'{year}年总舰长数'] = year_total
            stats[f'{year}年独立用户数'] = len(year_uids)
        
        # 各主播总舰长数
        for streamer in self.streamers:
            streamer_total = 0
            streamer_uids = set()
            
            for year in self.years:
                if streamer in self.data and year in self.data[streamer]:
                    streamer_total += len(self.data[streamer][year])
                    streamer_uids.update(self.data[streamer][year]['UID'].unique())
            
            stats[f'{streamer}总舰长数'] = streamer_total
            stats[f'{streamer}独立用户数'] = len(streamer_uids)
        
        return stats
    
    def get_guard_level_summary(self) -> pd.DataFrame:
        """获取舰长等级汇总"""
        summary = []
        
        for level, name in self.guard_level_names.items():
            level_data = {
                '舰长等级': name,
                '等级数值': level
            }
            
            # 统计各年份该等级的总数
            for year in self.years:
                year_total = 0
                
                for streamer in self.streamers:
                    if streamer in self.data and year in self.data[streamer]:
                        df = self.data[streamer][year]
                        year_total += len(df[df['Guard Level'] == level])
                
                level_data[f'{year}年总数'] = year_total
            
            # 计算变化
            if '2024年总数' in level_data and '2025年总数' in level_data:
                change = level_data['2025年总数'] - level_data['2024年总数']
                level_data['变化量'] = change
                
                if level_data['2024年总数'] > 0:
                    level_data['变化率(%)'] = round(change / level_data['2024年总数'] * 100, 2)
                else:
                    level_data['变化率(%)'] = 100 if level_data['2025年总数'] > 0 else 0
            
            summary.append(level_data)
        
        return pd.DataFrame(summary)
    
    def analyze_name_patterns(self) -> Dict[str, pd.DataFrame]:
        """分析用户名模式（包含主播名字的用户）"""
        name_patterns = {}
        
        for streamer in self.streamers:
            pattern_users = []
            
            for year in self.years:
                if streamer in self.data and year in self.data[streamer]:
                    df = self.data[streamer][year]
                    
                    # 查找包含主播名字的用户名
                    # 处理不同的主播名字变体
                    name_variants = {
                        '嘉然': ['嘉然', '然然', '嘉心糖'],
                        '乃琳': ['乃琳', '乃淇琳', '奶琳', '奶淇淋'],
                        '贝拉': ['贝拉', '拉姐', '贝极星']
                    }
                    
                    variants = name_variants.get(streamer, [streamer])
                    
                    for variant in variants:
                        matching_users = df[df['Name'].str.contains(variant, na=False, case=False)]
                        
                        if not matching_users.empty:
                            matching_users = matching_users.copy()
                            matching_users['匹配词'] = variant
                            matching_users['年份'] = year
                            pattern_users.append(matching_users[['UID', 'Name', 'Guard Level Name', '匹配词', '年份']])
            
            if pattern_users:
                all_pattern_users = pd.concat(pattern_users, ignore_index=True)
                
                # 去重并统计
                unique_users = all_pattern_users.drop_duplicates(subset=['UID', 'Name'])
                name_patterns[streamer] = unique_users
        
        return name_patterns

if __name__ == "__main__":
    # 测试基础分析
    loader = DataLoader()
    data = loader.load_all_data()
    
    analyzer = BasicAnalysis(data)
    
    print("=" * 50)
    print("舰长等级分布:")
    print("=" * 50)
    distribution = analyzer.get_guard_level_distribution()
    print(distribution.pivot_table(
        index=['主播', '舰长等级'],
        columns='年份',
        values='数量',
        fill_value=0
    ))
    
    print("\n" + "=" * 50)
    print("年度对比分析:")
    print("=" * 50)
    comparison = analyzer.get_yearly_comparison()
    print(comparison.to_string(index=False))
    
    print("\n" + "=" * 50)
    print("整体统计:")
    print("=" * 50)
    stats = analyzer.get_overall_statistics()
    for key, value in stats.items():
        print(f"{key}: {value}")
    
    print("\n" + "=" * 50)
    print("顶级支持者（总督）:")
    print("=" * 50)
    top_supporters = analyzer.get_top_supporters(5)
    for streamer, supporters in top_supporters.items():
        print(f"\n{streamer}的顶级支持者:")
        if not supporters.empty:
            print(supporters.to_string(index=False))