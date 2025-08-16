import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Set
from data_loader import DataLoader

class LoyaltyAnalysis:
    """用户忠诚度分析类"""
    
    def __init__(self, data: Dict[str, Dict[int, pd.DataFrame]]):
        self.data = data
        self.streamers = ['嘉然', '乃琳', '贝拉']
        self.years = [2024, 2025]
        self.guard_level_names = {
            1: '总督',
            2: '提督',
            3: '舰长'
        }
    
    def calculate_retention_rate(self) -> pd.DataFrame:
        """计算用户续航率（2024年舰长在2025年的保留率）"""
        retention_data = []
        
        for streamer in self.streamers:
            if streamer in self.data:
                # 获取2024和2025年的用户
                users_2024 = set()
                users_2025 = set()
                
                if 2024 in self.data[streamer]:
                    users_2024 = set(self.data[streamer][2024]['UID'].unique())
                
                if 2025 in self.data[streamer]:
                    users_2025 = set(self.data[streamer][2025]['UID'].unique())
                
                # 计算续航用户
                retained_users = users_2024 & users_2025
                new_users = users_2025 - users_2024
                lost_users = users_2024 - users_2025
                
                # 计算续航率
                retention_rate = (len(retained_users) / len(users_2024) * 100) if users_2024 else 0
                
                retention_data.append({
                    '主播': streamer,
                    '2024年用户数': len(users_2024),
                    '2025年用户数': len(users_2025),
                    '续航用户数': len(retained_users),
                    '新增用户数': len(new_users),
                    '流失用户数': len(lost_users),
                    '续航率(%)': round(retention_rate, 2),
                    '新增率(%)': round(len(new_users) / len(users_2025) * 100, 2) if users_2025 else 0,
                    '流失率(%)': round(len(lost_users) / len(users_2024) * 100, 2) if users_2024 else 0
                })
        
        return pd.DataFrame(retention_data)
    
    def analyze_guard_level_transition(self) -> Dict[str, pd.DataFrame]:
        """分析舰长等级变化（升级/降级/维持）"""
        transition_analysis = {}
        
        for streamer in self.streamers:
            if streamer in self.data and 2024 in self.data[streamer] and 2025 in self.data[streamer]:
                df_2024 = self.data[streamer][2024][['UID', 'Guard Level']].copy()
                df_2025 = self.data[streamer][2025][['UID', 'Guard Level']].copy()
                
                df_2024.columns = ['UID', 'Level_2024']
                df_2025.columns = ['UID', 'Level_2025']
                
                # 合并数据
                merged = pd.merge(df_2024, df_2025, on='UID', how='inner')
                
                # 计算等级变化
                merged['Level_Change'] = merged['Level_2025'] - merged['Level_2024']
                
                # 分类变化类型
                def categorize_change(change):
                    if change < 0:
                        return '升级'  # 数字变小表示等级提升（1是最高级）
                    elif change > 0:
                        return '降级'
                    else:
                        return '维持'
                
                merged['Change_Type'] = merged['Level_Change'].apply(categorize_change)
                
                # 添加等级名称
                merged['Level_2024_Name'] = merged['Level_2024'].map(self.guard_level_names)
                merged['Level_2025_Name'] = merged['Level_2025'].map(self.guard_level_names)
                
                # 创建转换矩阵
                transition_matrix = pd.crosstab(
                    merged['Level_2024_Name'],
                    merged['Level_2025_Name'],
                    margins=True,
                    margins_name='总计'
                )
                
                transition_analysis[streamer] = {
                    'details': merged,
                    'matrix': transition_matrix,
                    'summary': merged['Change_Type'].value_counts().to_dict()
                }
        
        return transition_analysis
    
    def calculate_loyalty_score(self) -> pd.DataFrame:
        """计算用户忠诚度评分"""
        all_users = {}
        
        # 收集所有用户的支持记录
        for streamer in self.streamers:
            for year in self.years:
                if streamer in self.data and year in self.data[streamer]:
                    df = self.data[streamer][year]
                    
                    for _, row in df.iterrows():
                        uid = row['UID']
                        
                        if uid not in all_users:
                            all_users[uid] = {
                                'Name': row['Name'],
                                'support_records': []
                            }
                        
                        all_users[uid]['support_records'].append({
                            'streamer': streamer,
                            'year': year,
                            'level': row['Guard Level']
                        })
        
        # 计算忠诚度评分
        loyalty_scores = []
        
        for uid, user_data in all_users.items():
            records = user_data['support_records']
            
            # 计算各项指标
            supported_streamers = set(r['streamer'] for r in records)
            supported_years = set(r['year'] for r in records)
            avg_level = np.mean([r['level'] for r in records])
            
            # 忠诚度评分公式
            # 基于：支持年数、支持主播数、平均等级
            score = 0
            
            # 年数贡献 (最高40分)
            score += len(supported_years) * 20
            
            # 主播数贡献 (最高30分)
            score += len(supported_streamers) * 10
            
            # 等级贡献 (最高30分)
            level_score = (4 - avg_level) * 10  # 1级=30分, 2级=20分, 3级=10分
            score += level_score
            
            # 连续支持加分
            if len(supported_years) == 2:
                score += 10
            
            loyalty_scores.append({
                'UID': uid,
                'Name': user_data['Name'],
                '支持主播数': len(supported_streamers),
                '支持主播': ', '.join(sorted(supported_streamers)),
                '支持年数': len(supported_years),
                '平均舰长等级': round(avg_level, 2),
                '忠诚度评分': round(score, 2),
                '支持记录数': len(records)
            })
        
        loyalty_df = pd.DataFrame(loyalty_scores)
        loyalty_df = loyalty_df.sort_values('忠诚度评分', ascending=False)
        
        return loyalty_df
    
    def identify_core_supporters(self, top_n: int = 50) -> pd.DataFrame:
        """识别核心支持者（高忠诚度用户）"""
        loyalty_df = self.calculate_loyalty_score()
        
        # 筛选核心支持者的条件
        core_supporters = loyalty_df[
            (loyalty_df['支持年数'] == 2) |  # 连续两年支持
            (loyalty_df['支持主播数'] >= 2) |  # 支持多个主播
            (loyalty_df['平均舰长等级'] <= 1.5)  # 高等级舰长
        ].head(top_n)
        
        return core_supporters
    
    def analyze_user_migration(self) -> Dict:
        """分析用户在不同主播间的迁移"""
        migration_data = {
            '新增用户流向': {},
            '流失用户去向': {},
            '主播间迁移': []
        }
        
        # 获取各主播2024和2025年的用户集合
        streamer_users = {}
        for streamer in self.streamers:
            streamer_users[streamer] = {
                2024: set(),
                2025: set()
            }
            
            if streamer in self.data:
                if 2024 in self.data[streamer]:
                    streamer_users[streamer][2024] = set(self.data[streamer][2024]['UID'].unique())
                if 2025 in self.data[streamer]:
                    streamer_users[streamer][2025] = set(self.data[streamer][2025]['UID'].unique())
        
        # 分析用户迁移
        for streamer_from in self.streamers:
            # 该主播2024年有但2025年没有的用户
            lost_users = streamer_users[streamer_from][2024] - streamer_users[streamer_from][2025]
            
            migration_data['流失用户去向'][streamer_from] = {}
            
            for streamer_to in self.streamers:
                if streamer_to != streamer_from:
                    # 检查流失用户是否去了其他主播
                    migrated = lost_users & streamer_users[streamer_to][2025]
                    
                    if migrated:
                        migration_data['流失用户去向'][streamer_from][streamer_to] = len(migrated)
                        
                        migration_data['主播间迁移'].append({
                            '从': streamer_from,
                            '到': streamer_to,
                            '迁移用户数': len(migrated)
                        })
        
        # 分析新增用户来源
        for streamer in self.streamers:
            new_users = streamer_users[streamer][2025] - streamer_users[streamer][2024]
            
            migration_data['新增用户流向'][streamer] = {
                '完全新用户': 0,
                '从其他主播来': {}
            }
            
            # 检查新用户是否曾支持其他主播
            for other_streamer in self.streamers:
                if other_streamer != streamer:
                    from_other = new_users & streamer_users[other_streamer][2024]
                    
                    if from_other:
                        migration_data['新增用户流向'][streamer]['从其他主播来'][other_streamer] = len(from_other)
            
            # 完全新用户（之前没有支持过任何主播）
            all_2024_users = set()
            for s in self.streamers:
                all_2024_users.update(streamer_users[s][2024])
            
            completely_new = new_users - all_2024_users
            migration_data['新增用户流向'][streamer]['完全新用户'] = len(completely_new)
        
        return migration_data
    
    def get_retention_matrix(self) -> pd.DataFrame:
        """生成用户留存矩阵"""
        matrix_data = []
        
        for streamer in self.streamers:
            row = {'主播': streamer}
            
            # 获取该主播的用户集合
            users_2024 = set()
            users_2025 = set()
            
            if streamer in self.data:
                if 2024 in self.data[streamer]:
                    users_2024 = set(self.data[streamer][2024]['UID'].unique())
                if 2025 in self.data[streamer]:
                    users_2025 = set(self.data[streamer][2025]['UID'].unique())
            
            # 计算各种用户群体
            row['2024独有'] = len(users_2024 - users_2025)
            row['2024-2025续航'] = len(users_2024 & users_2025)
            row['2025新增'] = len(users_2025 - users_2024)
            row['2024总计'] = len(users_2024)
            row['2025总计'] = len(users_2025)
            
            matrix_data.append(row)
        
        return pd.DataFrame(matrix_data)

if __name__ == "__main__":
    # 测试忠诚度分析
    loader = DataLoader()
    data = loader.load_all_data()
    
    analyzer = LoyaltyAnalysis(data)
    
    print("=" * 50)
    print("用户续航率分析:")
    print("=" * 50)
    retention = analyzer.calculate_retention_rate()
    print(retention.to_string(index=False))
    
    print("\n" + "=" * 50)
    print("用户留存矩阵:")
    print("=" * 50)
    matrix = analyzer.get_retention_matrix()
    print(matrix.to_string(index=False))
    
    print("\n" + "=" * 50)
    print("核心支持者TOP20:")
    print("=" * 50)
    core_supporters = analyzer.identify_core_supporters(20)
    print(core_supporters[['Name', '支持主播', '支持年数', '平均舰长等级', '忠诚度评分']].to_string(index=False))
    
    print("\n" + "=" * 50)
    print("用户迁移分析:")
    print("=" * 50)
    migration = analyzer.analyze_user_migration()
    
    if migration['主播间迁移']:
        migration_df = pd.DataFrame(migration['主播间迁移'])
        print(migration_df.to_string(index=False))