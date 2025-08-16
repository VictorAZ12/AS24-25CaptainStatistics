import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Set
from data_loader import DataLoader

class OverlapAnalysis:
    """舰长重叠分析类"""
    
    def __init__(self, data: Dict[str, Dict[int, pd.DataFrame]]):
        self.data = data
        self.streamers = ['嘉然', '乃琳', '贝拉']
        self.years = [2024, 2025]
        
    def get_captain_overlap_for_streamer(self, target_streamer: str, year: int) -> Dict:
        """获取某个主播某年舰长的重叠状况"""
        if target_streamer not in self.data or year not in self.data[target_streamer]:
            return {}
        
        # 获取目标主播的所有舰长
        target_captains = set(self.data[target_streamer][year]['UID'].unique())
        
        # 获取其他两个主播的舰长
        other_streamers = [s for s in self.streamers if s != target_streamer]
        other_captains = {}
        
        for streamer in other_streamers:
            if streamer in self.data and year in self.data[streamer]:
                other_captains[streamer] = set(self.data[streamer][year]['UID'].unique())
            else:
                other_captains[streamer] = set()
        
        # 分析重叠情况
        overlap_data = {}
        
        # 只是目标主播的舰长（不在其他任何主播那里）
        only_target = target_captains
        for other_set in other_captains.values():
            only_target = only_target - other_set
        overlap_data['仅目标主播'] = len(only_target)
        
        # 在另外两个主播那里都有舰长记录的
        if len(other_streamers) == 2:
            other1, other2 = other_streamers
            all_three = target_captains & other_captains[other1] & other_captains[other2]
            overlap_data['三位都有'] = len(all_three)
            
            # 只在某一个其他主播那里有记录的
            only_other1 = (target_captains & other_captains[other1]) - other_captains[other2]
            only_other2 = (target_captains & other_captains[other2]) - other_captains[other1]
            
            overlap_data[f'仅与{other1}重叠'] = len(only_other1)
            overlap_data[f'仅与{other2}重叠'] = len(only_other2)
        
        # 总数
        overlap_data['总数'] = len(target_captains)
        
        # 计算百分比
        total = overlap_data['总数']
        overlap_percentages = {}
        for key, value in overlap_data.items():
            if key != '总数':
                overlap_percentages[key] = (value / total * 100) if total > 0 else 0
        
        return {
            'counts': overlap_data,
            'percentages': overlap_percentages,
            'target_streamer': target_streamer,
            'year': year
        }
    
    def get_all_streamer_overlaps(self, year: int) -> Dict[str, Dict]:
        """获取所有主播在某年的重叠分析"""
        results = {}
        for streamer in self.streamers:
            results[streamer] = self.get_captain_overlap_for_streamer(streamer, year)
        return results
    
    def get_cross_streamer_combinations(self, year: int) -> Dict:
        """获取跨主播组合统计"""
        # 获取各主播的舰长集合
        captain_sets = {}
        for streamer in self.streamers:
            if streamer in self.data and year in self.data[streamer]:
                captain_sets[streamer] = set(self.data[streamer][year]['UID'].unique())
            else:
                captain_sets[streamer] = set()
        
        combinations = {}
        
        # 单独支持每个主播的人数
        for streamer in self.streamers:
            only_this = captain_sets[streamer]
            for other in self.streamers:
                if other != streamer:
                    only_this = only_this - captain_sets[other]
            combinations[f'仅{streamer}'] = len(only_this)
        
        # 两两组合
        for i, streamer1 in enumerate(self.streamers):
            for j, streamer2 in enumerate(self.streamers):
                if i < j:  # 避免重复
                    both = captain_sets[streamer1] & captain_sets[streamer2]
                    # 排除第三个主播
                    third_streamer = [s for s in self.streamers if s not in [streamer1, streamer2]][0]
                    only_both = both - captain_sets[third_streamer]
                    combinations[f'{streamer1}+{streamer2}'] = len(only_both)
        
        # 三个都支持
        all_three = captain_sets[self.streamers[0]]
        for streamer in self.streamers[1:]:
            all_three = all_three & captain_sets[streamer]
        combinations['三位都支持'] = len(all_three)
        
        # 总独立用户数
        all_users = set()
        for captain_set in captain_sets.values():
            all_users.update(captain_set)
        combinations['总独立用户'] = len(all_users)
        
        return combinations
    
    def analyze_guard_level_overlaps(self, target_streamer: str, year: int) -> Dict:
        """分析某主播不同等级舰长的重叠情况"""
        if target_streamer not in self.data or year not in self.data[target_streamer]:
            return {}
        
        target_df = self.data[target_streamer][year]
        
        # 按等级分组
        results = {}
        for level in [1, 2, 3]:  # 总督, 提督, 舰长
            level_name = {1: '总督', 2: '提督', 3: '舰长'}[level]
            level_users = set(target_df[target_df['Guard Level'] == level]['UID'].unique())
            
            if len(level_users) == 0:
                continue
            
            # 获取其他主播的舰长数据
            other_streamers = [s for s in self.streamers if s != target_streamer]
            other_all_captains = {}
            
            for other_streamer in other_streamers:
                if other_streamer in self.data and year in self.data[other_streamer]:
                    other_all_captains[other_streamer] = set(self.data[other_streamer][year]['UID'].unique())
                else:
                    other_all_captains[other_streamer] = set()
            
            # 分析重叠
            overlap_analysis = {}
            
            # 只在目标主播处有记录
            only_target = level_users
            for other_set in other_all_captains.values():
                only_target = only_target - other_set
            overlap_analysis['仅目标主播'] = len(only_target)
            
            # 与其他主播的各种组合
            if len(other_streamers) == 2:
                other1, other2 = other_streamers
                
                # 三位都有
                all_three = level_users & other_all_captains[other1] & other_all_captains[other2]
                overlap_analysis['三位都有'] = len(all_three)
                
                # 只与某一位重叠
                only_other1 = (level_users & other_all_captains[other1]) - other_all_captains[other2]
                only_other2 = (level_users & other_all_captains[other2]) - other_all_captains[other1]
                
                overlap_analysis[f'仅与{other1}重叠'] = len(only_other1)
                overlap_analysis[f'仅与{other2}重叠'] = len(only_other2)
            
            # 计算百分比
            total = len(level_users)
            percentages = {}
            for key, value in overlap_analysis.items():
                percentages[key] = (value / total * 100) if total > 0 else 0
            
            results[level_name] = {
                'counts': overlap_analysis,
                'percentages': percentages,
                'total': total
            }
        
        return results

if __name__ == "__main__":
    # 测试重叠分析
    loader = DataLoader()
    data = loader.load_all_data()
    
    analyzer = OverlapAnalysis(data)
    
    print("=" * 60)
    print("2024年舰长重叠分析:")
    print("=" * 60)
    
    overlaps_2024 = analyzer.get_all_streamer_overlaps(2024)
    for streamer, overlap_data in overlaps_2024.items():
        if overlap_data:
            print(f"\n{streamer}的舰长重叠情况:")
            for key, value in overlap_data['counts'].items():
                if key != '总数':
                    percentage = overlap_data['percentages'][key]
                    print(f"  {key}: {value} 人 ({percentage:.1f}%)")
            print(f"  总数: {overlap_data['counts']['总数']} 人")
    
    print("\n" + "=" * 60)
    print("跨主播组合统计:")
    print("=" * 60)
    combinations_2024 = analyzer.get_cross_streamer_combinations(2024)
    for key, value in combinations_2024.items():
        print(f"{key}: {value} 人")