import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import seaborn as sns
import pandas as pd
import numpy as np
from matplotlib_venn import venn3, venn3_circles
from typing import Dict, List, Tuple
import warnings
warnings.filterwarnings('ignore')

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans', 'Arial Unicode MS', 'Noto Sans CJK SC', 'WenQuanYi Micro Hei']
plt.rcParams['axes.unicode_minus'] = False

# 尝试设置中文字体
import matplotlib.font_manager as fm
available_fonts = [f.name for f in fm.fontManager.ttflist]
chinese_fonts = ['Noto Sans CJK SC', 'Noto Sans CJK JP', 'Noto Serif CJK SC', 'SimHei', 'Microsoft YaHei', 'WenQuanYi Micro Hei', 'Droid Sans Fallback']

font_found = False
for font in chinese_fonts:
    if font in available_fonts:
        plt.rcParams['font.sans-serif'] = [font] + plt.rcParams['font.sans-serif']
        font_found = True
        print(f"Using Chinese font: {font}")
        break

if not font_found:
    print("Warning: No Chinese font found, Chinese characters may not display properly")
    print("Available fonts:", available_fonts[:10])
else:
    print("Chinese font configuration successful!")

class Visualization:
    """可视化类"""
    
    def __init__(self):
        # 设置样式
        sns.set_style("whitegrid")
        self.streamers = ['嘉然', '乃琳', '贝拉']
        self.colors = {
            '嘉然': '#FF6B6B',
            '乃琳': '#B19CD9',
            '贝拉': '#87CEEB',
            '总督': '#FFD700',
            '提督': '#C0C0C0',
            '舰长': '#CD7F32'
        }
        
        # 中英文映射
        self.name_mapping = {
            '嘉然': 'Diana',
            '乃琳': 'Eileen', 
            '贝拉': 'Bella',
            '总督': 'Admiral',
            '提督': 'Vice Admiral',
            '舰长': 'Captain',
            '总计': 'Total',
            '单推': 'Single Support',
            '双推': 'Dual Support', 
            '全推': 'All Support'
        }
        
        # 反向映射
        self.reverse_mapping = {v: k for k, v in self.name_mapping.items()}
        
    def translate_to_english(self, text):
        """将中文转换为英文显示"""
        return self.name_mapping.get(text, text)
        
    def prepare_english_data(self, df, columns_to_translate):
        """准备英文显示的数据"""
        df_en = df.copy()
        for col in columns_to_translate:
            if col in df_en.columns:
                df_en[col] = df_en[col].map(self.translate_to_english).fillna(df_en[col])
        return df_en
        
    def create_guard_level_bar_chart(self, distribution_df: pd.DataFrame, save_path: str = None):
        """创建舰长等级分布柱状图"""
        fig, axes = plt.subplots(1, 2, figsize=(15, 6))
        
        # 准备英文数据
        df_en = self.prepare_english_data(distribution_df, ['主播', '舰长等级'])
        
        # 按年份分组
        for idx, year in enumerate([2024, 2025]):
            ax = axes[idx]
            year_data = df_en[df_en['年份'] == year]
            
            # 准备数据
            pivot_data = year_data.pivot(index='主播', columns='舰长等级', values='数量')
            pivot_data = pivot_data[['Admiral', 'Vice Admiral', 'Captain']]  # 确保顺序
            
            # 创建堆叠柱状图
            pivot_data.plot(kind='bar', stacked=True, ax=ax, 
                          color=[self.colors['总督'], self.colors['提督'], self.colors['舰长']])
            
            ax.set_title(f'{year} Guard Level Distribution by Streamer', fontsize=14, fontweight='bold')
            ax.set_xlabel('Streamer', fontsize=12)
            ax.set_ylabel('Count', fontsize=12)
            ax.set_xticklabels(ax.get_xticklabels(), rotation=0)
            ax.legend(title='Guard Level', loc='upper right')
            
            # 添加数值标签
            for container in ax.containers:
                ax.bar_label(container, label_type='center', fmt='%d')
        
        plt.suptitle('A-SOUL Birthday Guard Level Distribution Comparison', fontsize=16, fontweight='bold', y=1.02)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return fig
    
    def create_retention_heatmap(self, retention_data: pd.DataFrame, save_path: str = None):
        """创建用户续航率热力图"""
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # 准备英文数据
        df_en = self.prepare_english_data(retention_data, ['主播'])
        
        # 准备热力图数据
        heatmap_data = df_en[['主播', '续航率(%)', '新增率(%)', '流失率(%)']].set_index('主播')
        heatmap_data.index.name = 'Streamer'
        
        # 重命名列
        heatmap_data.columns = ['Retention Rate (%)', 'New User Rate (%)', 'Churn Rate (%)']
        
        # 创建热力图
        sns.heatmap(heatmap_data.T, annot=True, fmt='.1f', cmap='RdYlGn', 
                   center=50, vmin=0, vmax=100, cbar_kws={'label': 'Percentage (%)'},
                   linewidths=1, linecolor='white', ax=ax)
        
        ax.set_title('2024-2025 User Change Rate Heatmap', fontsize=14, fontweight='bold')
        ax.set_xlabel('')
        ax.set_ylabel('Metrics', fontsize=12)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return fig
    
    def create_venn_diagram(self, venn_data: Dict, year: int, save_path: str = None):
        """创建韦恩图"""
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # 准备韦恩图数据（保持原有key映射）
        subsets = (
            venn_data['仅嘉然'],
            venn_data['仅乃琳'],
            venn_data['嘉然∩乃琳'],
            venn_data['仅贝拉'],
            venn_data['嘉然∩贝拉'],
            venn_data['乃琳∩贝拉'],
            venn_data['嘉然∩乃琳∩贝拉']
        )
        
        # 创建韦恩图 - 使用英文标签
        v = venn3(subsets=subsets, set_labels=('Diana', 'Eileen', 'Bella'), ax=ax)
        
        # 设置颜色
        if v.get_patch_by_id('100'):
            v.get_patch_by_id('100').set_color(self.colors['嘉然'])
            v.get_patch_by_id('100').set_alpha(0.4)
        if v.get_patch_by_id('010'):
            v.get_patch_by_id('010').set_color(self.colors['乃琳'])
            v.get_patch_by_id('010').set_alpha(0.4)
        if v.get_patch_by_id('001'):
            v.get_patch_by_id('001').set_color(self.colors['贝拉'])
            v.get_patch_by_id('001').set_alpha(0.4)
        
        # 添加圆圈
        venn3_circles(subsets=subsets, ax=ax, linewidth=2)
        
        ax.set_title(f'{year} Captain Support Overlap Analysis\nTotal Users: {venn_data["总用户数"]}', 
                    fontsize=14, fontweight='bold')
        
        # 添加统计信息 - 使用英文
        stats_text = f"Diana Total: {venn_data['嘉然总计']}\n"
        stats_text += f"Eileen Total: {venn_data['乃琳总计']}\n"
        stats_text += f"Bella Total: {venn_data['贝拉总计']}\n"
        stats_text += f"All Three: {venn_data['嘉然∩乃琳∩贝拉']}"
        
        ax.text(0.02, 0.98, stats_text, transform=ax.transAxes,
               fontsize=10, verticalalignment='top',
               bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return fig
    
    def create_yearly_comparison_chart(self, comparison_df: pd.DataFrame, save_path: str = None):
        """创建年度对比图表"""
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # 准备英文数据
        df_en = self.prepare_english_data(comparison_df, ['主播', '舰长等级'])
        
        # 1. 总人数对比
        ax1 = axes[0, 0]
        total_data = df_en[df_en['舰长等级'] == 'Total']
        
        x = np.arange(len(total_data['主播']))
        width = 0.35
        
        bars1 = ax1.bar(x - width/2, total_data['2024年数量'], width, label='2024', color='skyblue')
        bars2 = ax1.bar(x + width/2, total_data['2025年数量'], width, label='2025', color='lightcoral')
        
        ax1.set_xlabel('Streamer')
        ax1.set_ylabel('Count')
        ax1.set_title('Annual Comparison of Total Captains by Streamer')
        ax1.set_xticks(x)
        ax1.set_xticklabels(total_data['主播'])
        ax1.legend()
        
        # 添加数值标签
        ax1.bar_label(bars1, padding=3)
        ax1.bar_label(bars2, padding=3)
        
        # 2. 变化率
        ax2 = axes[0, 1]
        change_data = total_data[['主播', '变化率(%)']].copy()
        colors_change = ['green' if x > 0 else 'red' for x in change_data['变化率(%)']]
        
        bars = ax2.bar(change_data['主播'], change_data['变化率(%)'], color=colors_change)
        ax2.set_xlabel('Streamer')
        ax2.set_ylabel('Change Rate (%)')
        ax2.set_title('Total Captain Count Change Rate')
        ax2.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
        ax2.bar_label(bars, fmt='%.1f%%', padding=3)
        
        # 3. 等级结构饼图 - 2024年
        ax3 = axes[1, 0]
        level_data_2024 = df_en[df_en['舰长等级'] != 'Total'].groupby('舰长等级')['2024年数量'].sum()
        # 重新排序确保正确的颜色映射
        level_order = ['Admiral', 'Vice Admiral', 'Captain']
        level_data_2024 = level_data_2024.reindex(level_order, fill_value=0)
        ax3.pie(level_data_2024, labels=level_data_2024.index, autopct='%1.1f%%',
               colors=[self.colors['总督'], self.colors['提督'], self.colors['舰长']])
        ax3.set_title('2024 Overall Guard Level Distribution')
        
        # 4. 等级结构饼图 - 2025年
        ax4 = axes[1, 1]
        level_data_2025 = df_en[df_en['舰长等级'] != 'Total'].groupby('舰长等级')['2025年数量'].sum()
        level_data_2025 = level_data_2025.reindex(level_order, fill_value=0)
        ax4.pie(level_data_2025, labels=level_data_2025.index, autopct='%1.1f%%',
               colors=[self.colors['总督'], self.colors['提督'], self.colors['舰长']])
        ax4.set_title('2025 Overall Guard Level Distribution')
        
        plt.suptitle('A-SOUL Birthday Data Annual Comparison Analysis', fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return fig
    
    def create_support_pattern_chart(self, pattern_df: pd.DataFrame, save_path: str = None):
        """创建支持模式分析图"""
        fig, axes = plt.subplots(1, 2, figsize=(15, 6))
        
        # 准备英文数据
        df_en = self.prepare_english_data(pattern_df, ['类型'])
        
        # 按年份分组
        for idx, year in enumerate([2024, 2025]):
            ax = axes[idx]
            year_data = df_en[df_en['年份'] == year]
            
            # 按类型分组统计
            type_summary = year_data.groupby('类型')['用户数'].sum()
            
            # 创建饼图
            colors_map = {'Single Support': '#FFB6C1', 'Dual Support': '#DDA0DD', 'All Support': '#98FB98'}
            colors_list = [colors_map.get(t, '#CCCCCC') for t in type_summary.index]
            
            wedges, texts, autotexts = ax.pie(type_summary, labels=type_summary.index, 
                                              autopct='%1.1f%%', colors=colors_list,
                                              explode=[0.05] * len(type_summary))
            
            # 添加具体数字
            for i, (wedge, text, autotext) in enumerate(zip(wedges, texts, autotexts)):
                autotext.set_text(f'{type_summary.iloc[i]}\n({autotext.get_text()})')
            
            ax.set_title(f'{year} Support Pattern Distribution', fontsize=14, fontweight='bold')
        
        plt.suptitle('User Support Pattern Analysis', fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return fig
    
    def create_migration_sankey(self, migration_data: List[Dict], save_path: str = None):
        """创建用户迁移桑基图（简化版条形图）"""
        fig, ax = plt.subplots(figsize=(12, 8))
        
        if not migration_data:
            ax.text(0.5, 0.5, 'No Migration Data', ha='center', va='center', fontsize=14)
            return fig
        
        # 转换为DataFrame
        migration_df = pd.DataFrame(migration_data)
        
        # 创建条形图 - 使用英文标签
        labels = []
        for _, row in migration_df.iterrows():
            from_en = self.translate_to_english(row['从'])
            to_en = self.translate_to_english(row['到'])
            labels.append(f"{from_en} → {to_en}")
        
        values = migration_df['迁移用户数'].values
        
        colors_map = {
            '嘉然': '#FF6B6B',
            '乃琳': '#B19CD9',
            '贝拉': '#87CEEB'
        }
        
        bar_colors = []
        for _, row in migration_df.iterrows():
            from_streamer = row['从']
            bar_colors.append(colors_map.get(from_streamer, '#999999'))
        
        bars = ax.barh(labels, values, color=bar_colors, alpha=0.7)
        
        ax.set_xlabel('Migration User Count', fontsize=12)
        ax.set_title('2024-2025 User Migration Between Streamers', fontsize=14, fontweight='bold')
        
        # 添加数值标签
        for bar in bars:
            width = bar.get_width()
            ax.text(width, bar.get_y() + bar.get_height()/2, 
                   f'{int(width)}', ha='left', va='center', fontweight='bold')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return fig
    
    def create_loyalty_distribution(self, loyalty_df: pd.DataFrame, save_path: str = None):
        """创建忠诚度分布图"""
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # 1. 忠诚度得分分布直方图
        ax1 = axes[0, 0]
        ax1.hist(loyalty_df['忠诚度评分'], bins=30, color='steelblue', edgecolor='black', alpha=0.7)
        ax1.set_xlabel('Loyalty Score')
        ax1.set_ylabel('User Count')
        ax1.set_title('User Loyalty Score Distribution')
        ax1.axvline(loyalty_df['忠诚度评分'].median(), color='red', 
                   linestyle='dashed', linewidth=2, label=f'Median: {loyalty_df["忠诚度评分"].median():.1f}')
        ax1.legend()
        
        # 2. 支持主播数分布
        ax2 = axes[0, 1]
        support_count = loyalty_df['支持主播数'].value_counts().sort_index()
        ax2.bar(support_count.index, support_count.values, color=['#FFB6C1', '#DDA0DD', '#98FB98'])
        ax2.set_xlabel('Number of Supported Streamers')
        ax2.set_ylabel('User Count')
        ax2.set_title('Distribution of Streamers Supported per User')
        ax2.set_xticks([1, 2, 3])
        
        for i, v in enumerate(support_count.values):
            ax2.text(support_count.index[i], v, str(v), ha='center', va='bottom')
        
        # 3. 平均舰长等级分布
        ax3 = axes[1, 0]
        ax3.hist(loyalty_df['平均舰长等级'], bins=20, color='coral', edgecolor='black', alpha=0.7)
        ax3.set_xlabel('Average Guard Level')
        ax3.set_ylabel('User Count')
        ax3.set_title('User Average Guard Level Distribution')
        ax3.set_xticks([1, 1.5, 2, 2.5, 3])
        ax3.set_xticklabels(['1.0\n(Admiral)', '1.5', '2.0\n(Vice Admiral)', '2.5', '3.0\n(Captain)'])
        
        # 4. TOP20忠诚用户
        ax4 = axes[1, 1]
        top20 = loyalty_df.head(20)
        
        # 创建简化的条形图
        y_pos = np.arange(len(top20))
        ax4.barh(y_pos, top20['忠诚度评分'], color='gold', alpha=0.7)
        ax4.set_yticks(y_pos)
        ax4.set_yticklabels([name[:10] + '...' if len(name) > 10 else name 
                            for name in top20['Name']], fontsize=8)
        ax4.set_xlabel('Loyalty Score')
        ax4.set_title('TOP20 Loyal Users')
        ax4.invert_yaxis()
        
        plt.suptitle('User Loyalty Comprehensive Analysis', fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return fig
    
    def create_captain_overlap_pie_charts(self, overlap_data: Dict[str, Dict], year: int, save_path: str = None):
        """创建舰长重叠饼图 - 显示每个主播的舰长中有多少与其他主播重叠"""
        fig, axes = plt.subplots(1, 3, figsize=(18, 6))
        
        colors = ['#FF9999', '#66B2FF', '#99FF99', '#FFCC99', '#FF99CC', '#99FFCC']
        
        for idx, streamer in enumerate(self.streamers):
            ax = axes[idx]
            
            if streamer not in overlap_data or not overlap_data[streamer]:
                ax.text(0.5, 0.5, 'No Data', ha='center', va='center', fontsize=14)
                ax.set_title(f'{self.translate_to_english(streamer)} ({year})')
                continue
            
            data = overlap_data[streamer]
            counts = data['counts']
            percentages = data['percentages']
            
            # 准备饼图数据 - 排除总数
            labels = []
            values = []
            colors_used = []
            
            # 定义标签映射
            label_mapping = {
                '仅目标主播': f'Only {self.translate_to_english(streamer)}',
                '三位都有': 'All Three',
                '仅与嘉然重叠': 'Only + Diana',
                '仅与乃琳重叠': 'Only + Eileen', 
                '仅与贝拉重叠': 'Only + Bella'
            }
            
            color_idx = 0
            for key, value in counts.items():
                if key != '总数' and value > 0:
                    # 翻译标签
                    if key in label_mapping:
                        label = label_mapping[key]
                    else:
                        # 处理动态生成的标签
                        if '仅与' in key and '重叠' in key:
                            other_streamer = key.replace('仅与', '').replace('重叠', '')
                            other_en = self.translate_to_english(other_streamer)
                            label = f'Only + {other_en}'
                        else:
                            label = key
                    
                    labels.append(f'{label}\n{value} ({percentages[key]:.1f}%)')
                    values.append(value)
                    colors_used.append(colors[color_idx % len(colors)])
                    color_idx += 1
            
            if values:
                ax.pie(values, labels=labels, colors=colors_used, 
                       autopct='', startangle=90)
            
            ax.set_title(f'{self.translate_to_english(streamer)} Captains ({year})\nTotal: {counts["总数"]}', 
                        fontsize=12, fontweight='bold')
        
        plt.suptitle(f'{year} Captain Overlap Analysis by Streamer', fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return fig
    
    def create_cross_streamer_combinations_chart(self, combinations_data: Dict, year: int, save_path: str = None):
        """创建跨主播组合统计图"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        
        # 准备数据
        single_support = {}
        dual_support = {}
        
        for key, value in combinations_data.items():
            if key.startswith('仅'):
                streamer = key.replace('仅', '')
                single_support[self.translate_to_english(streamer)] = value
            elif '+' in key and key != '三位都支持':
                streamers = key.split('+')
                en_key = f"{self.translate_to_english(streamers[0])}+{self.translate_to_english(streamers[1])}"
                dual_support[en_key] = value
        
        # 左图：单支持 vs 多支持概览
        overview_labels = ['Single Support', 'Dual Support', 'All Three Support']
        overview_values = [
            sum(single_support.values()),
            sum(dual_support.values()),
            combinations_data['三位都支持']
        ]
        
        colors1 = ['#FFB6C1', '#DDA0DD', '#98FB98']
        
        wedges, texts, autotexts = ax1.pie(overview_values, labels=overview_labels, autopct='%1.1f%%', 
                                          colors=colors1, startangle=90)
        
        # 添加具体数字
        for i, (wedge, text, autotext) in enumerate(zip(wedges, texts, autotexts)):
            autotext.set_text(f'{overview_values[i]}\n({autotext.get_text()})')
        
        ax1.set_title(f'{year} Support Pattern Overview\nTotal Users: {combinations_data["总独立用户"]}', 
                     fontsize=12, fontweight='bold')
        
        # 右图：详细组合
        all_labels = []
        all_values = []
        all_colors = []
        
        # 添加单支持数据
        for label, value in single_support.items():
            all_labels.append(f'Only {label}\n{value}')
            all_values.append(value)
            all_colors.append('#FFB6C1')
        
        # 添加双支持数据
        for label, value in dual_support.items():
            all_labels.append(f'{label}\n{value}')
            all_values.append(value)
            all_colors.append('#DDA0DD')
        
        # 添加三支持数据
        all_labels.append(f'All Three\n{combinations_data["三位都支持"]}')
        all_values.append(combinations_data['三位都支持'])
        all_colors.append('#98FB98')
        
        ax2.pie(all_values, labels=all_labels, colors=all_colors, startangle=90)
        ax2.set_title(f'{year} Detailed Support Combinations', fontsize=12, fontweight='bold')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return fig

if __name__ == "__main__":
    # 测试可视化
    print("可视化模块已创建，请运行主程序生成图表")