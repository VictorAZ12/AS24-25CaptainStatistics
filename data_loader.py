import pandas as pd
import os
from typing import Dict, List, Tuple
import warnings
warnings.filterwarnings('ignore')

class DataLoader:
    """数据加载和清洗类"""
    
    def __init__(self, data_dir: str = '.'):
        self.data_dir = data_dir
        self.streamers = ['嘉然', '乃琳', '贝拉']
        self.years = [2024, 2025]
        self.guard_level_names = {
            1: '总督',
            2: '提督', 
            3: '舰长'
        }
        
    def load_single_file(self, filepath: str) -> pd.DataFrame:
        """加载单个CSV文件"""
        try:
            df = pd.read_csv(filepath, encoding='utf-8-sig')
            
            # 清理列名（去除BOM和空格）
            df.columns = df.columns.str.strip()
            
            # 确保UID列为字符串类型（避免科学计数法）
            if 'UID' in df.columns:
                df['UID'] = df['UID'].astype(str).str.replace('"', '').str.strip()
            
            # 清理Name列
            if 'Name' in df.columns:
                df['Name'] = df['Name'].astype(str).str.replace('"', '').str.strip()
                
            # 确保Guard Level为整数
            if 'Guard Level' in df.columns:
                df['Guard Level'] = pd.to_numeric(df['Guard Level'], errors='coerce').fillna(3).astype(int)
                
            # 添加舰长等级名称
            df['Guard Level Name'] = df['Guard Level'].map(self.guard_level_names)
            
            return df
        except Exception as e:
            print(f"加载文件 {filepath} 时出错: {e}")
            return pd.DataFrame()
    
    def load_all_data(self) -> Dict[str, Dict[int, pd.DataFrame]]:
        """加载所有主播的数据"""
        data = {}
        
        for streamer in self.streamers:
            data[streamer] = {}
            for year in self.years:
                filename = f"{streamer}{year}生日舰长列表.csv"
                filepath = os.path.join(self.data_dir, filename)
                
                if os.path.exists(filepath):
                    df = self.load_single_file(filepath)
                    if not df.empty:
                        df['Streamer'] = streamer
                        df['Year'] = year
                        data[streamer][year] = df
                        print(f"已加载 {filename}: {len(df)} 条记录")
                else:
                    print(f"文件不存在: {filename}")
        
        return data
    
    def load_anniversary_data(self) -> pd.DataFrame:
        """加载周年纪念数据"""
        filepath = os.path.join(self.data_dir, "2024周年output_24anni.csv")
        if os.path.exists(filepath):
            df = self.load_single_file(filepath)
            print(f"已加载周年数据: {len(df)} 条记录")
            return df
        else:
            print("周年数据文件不存在")
            return pd.DataFrame()
    
    def combine_all_data(self, data: Dict[str, Dict[int, pd.DataFrame]]) -> pd.DataFrame:
        """合并所有数据到一个DataFrame"""
        all_dfs = []
        
        for streamer, years_data in data.items():
            for year, df in years_data.items():
                all_dfs.append(df)
        
        if all_dfs:
            combined_df = pd.concat(all_dfs, ignore_index=True)
            return combined_df
        else:
            return pd.DataFrame()
    
    def get_summary_stats(self, data: Dict[str, Dict[int, pd.DataFrame]]) -> pd.DataFrame:
        """获取数据摘要统计"""
        summary = []
        
        for streamer in self.streamers:
            for year in self.years:
                if streamer in data and year in data[streamer]:
                    df = data[streamer][year]
                    
                    # 统计各等级舰长数量
                    guard_counts = df['Guard Level'].value_counts().to_dict()
                    
                    summary.append({
                        '主播': streamer,
                        '年份': year,
                        '总人数': len(df),
                        '总督数': guard_counts.get(1, 0),
                        '提督数': guard_counts.get(2, 0),
                        '舰长数': guard_counts.get(3, 0)
                    })
        
        return pd.DataFrame(summary)
    
    def clean_and_standardize_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """清洗和标准化数据"""
        # 移除重复的UID（保留第一次出现）
        if 'UID' in df.columns:
            df = df.drop_duplicates(subset=['UID', 'Streamer', 'Year'], keep='first')
        
        # 填充缺失值
        df = df.fillna({
            'Guard Level': 3,
            'Accompany': 0
        })
        
        return df

if __name__ == "__main__":
    # 测试数据加载
    loader = DataLoader()
    
    print("=" * 50)
    print("开始加载数据...")
    print("=" * 50)
    
    # 加载所有数据
    all_data = loader.load_all_data()
    
    # 加载周年数据
    anniversary_data = loader.load_anniversary_data()
    
    # 获取摘要统计
    summary = loader.get_summary_stats(all_data)
    
    print("\n" + "=" * 50)
    print("数据摘要统计:")
    print("=" * 50)
    print(summary.to_string(index=False))
    
    # 合并所有数据
    combined_data = loader.combine_all_data(all_data)
    
    if not combined_data.empty:
        print(f"\n合并后总记录数: {len(combined_data)}")
        print(f"唯一用户数: {combined_data['UID'].nunique()}")