import pandas as pd
import numpy as np
from typing import Dict, List, Set, Tuple
from data_loader import DataLoader

class CrossStreamerAnalysis:
    """跨主播支持分析类"""
    
    def __init__(self, data: Dict[str, Dict[int, pd.DataFrame]]):
        self.data = data
        self.streamers = ['嘉然', '乃琳', '贝拉']
        self.years = [2024, 2025]
        
    def get_user_support_matrix(self, year: int) -> Dict:
        """获取指定年份的用户支持矩阵"""
        # 获取每个主播的支持者集合
        streamer_supporters = {}
        
        for streamer in self.streamers:
            if streamer in self.data and year in self.data[streamer]:
                supporters = set(self.data[streamer][year]['UID'].unique())
                streamer_supporters[streamer] = supporters
            else:
                streamer_supporters[streamer] = set()
        
        # 计算各种组合
        matrix = {
            '仅支持单个主播': {},
            '支持两个主播': {},
            '支持全部三个主播': set(),
            '各主播独占用户': {},
            '主播组合详情': {}
        }
        
        # 获取所有用户
        all_users = set()
        for supporters in streamer_supporters.values():
            all_users.update(supporters)
        
        # 分析每个用户的支持情况
        user_support_count = {}
        for uid in all_users:
            supported = []
            for streamer, supporters in streamer_supporters.items():
                if uid in supporters:
                    supported.append(streamer)
            user_support_count[uid] = supported
        
        # 统计各种支持模式
        for uid, supported_streamers in user_support_count.items():
            count = len(supported_streamers)
            
            if count == 1:
                streamer = supported_streamers[0]
                if streamer not in matrix['仅支持单个主播']:
                    matrix['仅支持单个主播'][streamer] = set()
                matrix['仅支持单个主播'][streamer].add(uid)
                
            elif count == 2:
                combo = tuple(sorted(supported_streamers))
                if combo not in matrix['支持两个主播']:
                    matrix['支持两个主播'][combo] = set()
                matrix['支持两个主播'][combo].add(uid)
                
            elif count == 3:
                matrix['支持全部三个主播'].add(uid)
        
        # 计算各主播的独占用户（只支持该主播的用户）
        for streamer in self.streamers:
            if streamer in matrix['仅支持单个主播']:
                matrix['各主播独占用户'][streamer] = len(matrix['仅支持单个主播'][streamer])
            else:
                matrix['各主播独占用户'][streamer] = 0
        
        return matrix
    
    def analyze_common_supporters(self) -> pd.DataFrame:
        """分析共同支持者统计"""
        results = []
        
        for year in self.years:
            matrix = self.get_user_support_matrix(year)
            
            # 统计单推用户
            for streamer in self.streamers:
                single_count = len(matrix['仅支持单个主播'].get(streamer, set()))
                results.append({
                    '年份': year,
                    '支持模式': f'仅{streamer}',
                    '用户数': single_count,
                    '类型': '单推'
                })
            
            # 统计双推用户
            for combo, users in matrix['支持两个主播'].items():
                combo_name = '+'.join(combo)
                results.append({
                    '年份': year,
                    '支持模式': combo_name,
                    '用户数': len(users),
                    '类型': '双推'
                })
            
            # 统计全推用户
            results.append({
                '年份': year,
                '支持模式': '嘉然+乃琳+贝拉',
                '用户数': len(matrix['支持全部三个主播']),
                '类型': '全推'
            })
        
        return pd.DataFrame(results)
    
    def get_venn_diagram_data(self, year: int) -> Dict:
        """获取韦恩图数据"""
        # 获取各主播的支持者
        supporters = {}
        for streamer in self.streamers:
            if streamer in self.data and year in self.data[streamer]:
                supporters[streamer] = set(self.data[streamer][year]['UID'].unique())
            else:
                supporters[streamer] = set()
        
        # 计算各个区域的数量
        venn_data = {
            '仅嘉然': len(supporters['嘉然'] - supporters['乃琳'] - supporters['贝拉']),
            '仅乃琳': len(supporters['乃琳'] - supporters['嘉然'] - supporters['贝拉']),
            '仅贝拉': len(supporters['贝拉'] - supporters['嘉然'] - supporters['乃琳']),
            '嘉然∩乃琳': len((supporters['嘉然'] & supporters['乃琳']) - supporters['贝拉']),
            '嘉然∩贝拉': len((supporters['嘉然'] & supporters['贝拉']) - supporters['乃琳']),
            '乃琳∩贝拉': len((supporters['乃琳'] & supporters['贝拉']) - supporters['嘉然']),
            '嘉然∩乃琳∩贝拉': len(supporters['嘉然'] & supporters['乃琳'] & supporters['贝拉']),
            '嘉然总计': len(supporters['嘉然']),
            '乃琳总计': len(supporters['乃琳']),
            '贝拉总计': len(supporters['贝拉']),
            '总用户数': len(supporters['嘉然'] | supporters['乃琳'] | supporters['贝拉'])
        }
        
        return venn_data
    
    def analyze_exclusive_patterns(self) -> pd.DataFrame:
        """分析独特支持模式"""
        patterns = []
        
        for year in self.years:
            matrix = self.get_user_support_matrix(year)
            
            # 分析"支持两个但不支持第三个"的模式
            two_streamer_combos = [
                ('嘉然', '乃琳', '贝拉'),
                ('嘉然', '贝拉', '乃琳'),
                ('乃琳', '贝拉', '嘉然')
            ]
            
            for support1, support2, not_support in two_streamer_combos:
                combo = tuple(sorted([support1, support2]))
                if combo in matrix['支持两个主播']:
                    count = len(matrix['支持两个主播'][combo])
                    patterns.append({
                        '年份': year,
                        '模式描述': f'支持{support1}和{support2}但不支持{not_support}',
                        '用户数': count,
                        '占该年总用户比例(%)': 0  # 后续计算
                    })
        
        # 计算百分比
        for pattern in patterns:
            year = pattern['年份']
            total_users = 0
            
            for streamer in self.streamers:
                if streamer in self.data and year in self.data[streamer]:
                    total_users += len(self.data[streamer][year]['UID'].unique())
            
            if total_users > 0:
                # 去重后的总用户数
                all_users = set()
                for streamer in self.streamers:
                    if streamer in self.data and year in self.data[streamer]:
                        all_users.update(self.data[streamer][year]['UID'].unique())
                
                pattern['占该年总用户比例(%)'] = round(pattern['用户数'] / len(all_users) * 100, 2)
        
        return pd.DataFrame(patterns)
    
    def find_super_fans(self) -> pd.DataFrame:
        """找出超级粉丝（支持多个主播且等级高）"""
        super_fans = []
        
        # 收集所有用户的支持记录
        user_records = {}
        
        for streamer in self.streamers:
            for year in self.years:
                if streamer in self.data and year in self.data[streamer]:
                    df = self.data[streamer][year]
                    
                    for _, row in df.iterrows():
                        uid = row['UID']
                        
                        if uid not in user_records:
                            user_records[uid] = {
                                'Name': row['Name'],
                                'records': []
                            }
                        
                        user_records[uid]['records'].append({
                            'streamer': streamer,
                            'year': year,
                            'level': row['Guard Level'],
                            'level_name': row.get('Guard Level Name', '')
                        })
        
        # 分析每个用户
        for uid, data in user_records.items():
            records = data['records']
            
            # 统计支持情况
            streamers_supported = set(r['streamer'] for r in records)
            years_active = set(r['year'] for r in records)
            
            # 计算平均等级和最高等级
            levels = [r['level'] for r in records]
            avg_level = np.mean(levels)
            best_level = min(levels)  # 1是最高级
            
            # 判断是否为超级粉丝（支持2个以上主播或平均等级<=2）
            if len(streamers_supported) >= 2 or avg_level <= 2:
                # 统计各主播各年的支持情况
                support_detail = []
                for year in sorted(years_active):
                    year_support = []
                    for streamer in self.streamers:
                        streamer_records = [r for r in records if r['streamer'] == streamer and r['year'] == year]
                        if streamer_records:
                            level = streamer_records[0]['level']
                            level_name = {1: '总督', 2: '提督', 3: '舰长'}.get(level, '')
                            year_support.append(f"{streamer}({level_name})")
                    
                    if year_support:
                        support_detail.append(f"{year}年: {', '.join(year_support)}")
                
                super_fans.append({
                    'UID': uid,
                    'Name': data['Name'],
                    '支持主播数': len(streamers_supported),
                    '活跃年数': len(years_active),
                    '平均等级': round(avg_level, 2),
                    '最高等级': {1: '总督', 2: '提督', 3: '舰长'}.get(best_level, ''),
                    '支持详情': '; '.join(support_detail),
                    '超级粉丝得分': round((4 - avg_level) * 30 + len(streamers_supported) * 20 + len(years_active) * 10, 2)
                })
        
        super_fans_df = pd.DataFrame(super_fans)
        super_fans_df = super_fans_df.sort_values('超级粉丝得分', ascending=False)
        
        return super_fans_df
    
    def compare_support_patterns_yearly(self) -> pd.DataFrame:
        """比较年度间支持模式的变化"""
        comparison = []
        
        # 获取两年的支持矩阵
        matrix_2024 = self.get_user_support_matrix(2024)
        matrix_2025 = self.get_user_support_matrix(2025)
        
        # 比较单推用户变化
        for streamer in self.streamers:
            count_2024 = len(matrix_2024['仅支持单个主播'].get(streamer, set()))
            count_2025 = len(matrix_2025['仅支持单个主播'].get(streamer, set()))
            
            comparison.append({
                '支持模式': f'仅{streamer}',
                '类型': '单推',
                '2024年用户数': count_2024,
                '2025年用户数': count_2025,
                '变化量': count_2025 - count_2024,
                '变化率(%)': round((count_2025 - count_2024) / count_2024 * 100, 2) if count_2024 > 0 else 0
            })
        
        # 比较双推用户变化
        all_combos = set()
        all_combos.update(matrix_2024['支持两个主播'].keys())
        all_combos.update(matrix_2025['支持两个主播'].keys())
        
        for combo in all_combos:
            count_2024 = len(matrix_2024['支持两个主播'].get(combo, set()))
            count_2025 = len(matrix_2025['支持两个主播'].get(combo, set()))
            
            combo_name = '+'.join(combo)
            comparison.append({
                '支持模式': combo_name,
                '类型': '双推',
                '2024年用户数': count_2024,
                '2025年用户数': count_2025,
                '变化量': count_2025 - count_2024,
                '变化率(%)': round((count_2025 - count_2024) / count_2024 * 100, 2) if count_2024 > 0 else (100 if count_2025 > 0 else 0)
            })
        
        # 比较全推用户变化
        count_2024 = len(matrix_2024['支持全部三个主播'])
        count_2025 = len(matrix_2025['支持全部三个主播'])
        
        comparison.append({
            '支持模式': '嘉然+乃琳+贝拉',
            '类型': '全推',
            '2024年用户数': count_2024,
            '2025年用户数': count_2025,
            '变化量': count_2025 - count_2024,
            '变化率(%)': round((count_2025 - count_2024) / count_2024 * 100, 2) if count_2024 > 0 else (100 if count_2025 > 0 else 0)
        })
        
        return pd.DataFrame(comparison)

if __name__ == "__main__":
    # 测试跨主播分析
    loader = DataLoader()
    data = loader.load_all_data()
    
    analyzer = CrossStreamerAnalysis(data)
    
    print("=" * 50)
    print("共同支持者统计:")
    print("=" * 50)
    common = analyzer.analyze_common_supporters()
    print(common.to_string(index=False))
    
    print("\n" + "=" * 50)
    print("2024年韦恩图数据:")
    print("=" * 50)
    venn_2024 = analyzer.get_venn_diagram_data(2024)
    for key, value in venn_2024.items():
        print(f"{key}: {value}")
    
    print("\n" + "=" * 50)
    print("支持模式年度对比:")
    print("=" * 50)
    comparison = analyzer.compare_support_patterns_yearly()
    print(comparison.to_string(index=False))
    
    print("\n" + "=" * 50)
    print("超级粉丝TOP20:")
    print("=" * 50)
    super_fans = analyzer.find_super_fans()
    if not super_fans.empty:
        print(super_fans.head(20)[['Name', '支持主播数', '平均等级', '超级粉丝得分']].to_string(index=False))