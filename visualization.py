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
plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

class Visualization:
    """可视化类"""
    
    def __init__(self):
        # 设置样式
        sns.set_style("whitegrid")
        self.colors = {
            '嘉然': '#FF6B6B',
            '乃琳': '#B19CD9',
            '贝拉': '#87CEEB',
            '总督': '#FFD700',
            '提督': '#C0C0C0',
            '舰长': '#CD7F32'
        }
        
    def create_guard_level_bar_chart(self, distribution_df: pd.DataFrame, save_path: str = None):
        """创建舰长等级分布柱状图"""
        fig, axes = plt.subplots(1, 2, figsize=(15, 6))
        
        # 按年份分组
        for idx, year in enumerate([2024, 2025]):
            ax = axes[idx]
            year_data = distribution_df[distribution_df['年份'] == year]
            
            # 准备数据
            pivot_data = year_data.pivot(index='主播', columns='舰长等级', values='数量')
            pivot_data = pivot_data[['总督', '提督', '舰长']]  # 确保顺序
            
            # 创建堆叠柱状图
            pivot_data.plot(kind='bar', stacked=True, ax=ax, 
                          color=[self.colors['总督'], self.colors['提督'], self.colors['舰长']])
            
            ax.set_title(f'{year}年各主播舰长等级分布', fontsize=14, fontweight='bold')
            ax.set_xlabel('主播', fontsize=12)
            ax.set_ylabel('人数', fontsize=12)
            ax.set_xticklabels(ax.get_xticklabels(), rotation=0)
            ax.legend(title='舰长等级', loc='upper right')
            
            # 添加数值标签
            for container in ax.containers:
                ax.bar_label(container, label_type='center', fmt='%d')
        
        plt.suptitle('A-SOUL 生日会舰长等级分布对比', fontsize=16, fontweight='bold', y=1.02)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return fig
    
    def create_retention_heatmap(self, retention_data: pd.DataFrame, save_path: str = None):
        """创建用户续航率热力图"""
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # 准备热力图数据
        heatmap_data = retention_data[['主播', '续航率(%)', '新增率(%)', '流失率(%)']].set_index('主播')
        
        # 创建热力图
        sns.heatmap(heatmap_data.T, annot=True, fmt='.1f', cmap='RdYlGn', 
                   center=50, vmin=0, vmax=100, cbar_kws={'label': '百分比(%)'},
                   linewidths=1, linecolor='white', ax=ax)
        
        ax.set_title('2024-2025年用户变化率热力图', fontsize=14, fontweight='bold')
        ax.set_xlabel('')
        ax.set_ylabel('指标', fontsize=12)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return fig
    
    def create_venn_diagram(self, venn_data: Dict, year: int, save_path: str = None):
        """创建韦恩图"""
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # 准备韦恩图数据
        subsets = (
            venn_data['仅嘉然'],
            venn_data['仅乃琳'],
            venn_data['嘉然∩乃琳'],
            venn_data['仅贝拉'],
            venn_data['嘉然∩贝拉'],
            venn_data['乃琳∩贝拉'],
            venn_data['嘉然∩乃琳∩贝拉']
        )
        
        # 创建韦恩图
        v = venn3(subsets=subsets, set_labels=('嘉然', '乃琳', '贝拉'), ax=ax)
        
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
        
        ax.set_title(f'{year}年舰长支持重叠分析\n总用户数: {venn_data["总用户数"]}', 
                    fontsize=14, fontweight='bold')
        
        # 添加统计信息
        stats_text = f"嘉然总计: {venn_data['嘉然总计']}\n"
        stats_text += f"乃琳总计: {venn_data['乃琳总计']}\n"
        stats_text += f"贝拉总计: {venn_data['贝拉总计']}\n"
        stats_text += f"全员推: {venn_data['嘉然∩乃琳∩贝拉']}"
        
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
        
        # 1. 总人数对比
        ax1 = axes[0, 0]
        total_data = comparison_df[comparison_df['舰长等级'] == '总计']
        
        x = np.arange(len(total_data['主播']))
        width = 0.35
        
        bars1 = ax1.bar(x - width/2, total_data['2024年数量'], width, label='2024年', color='skyblue')
        bars2 = ax1.bar(x + width/2, total_data['2025年数量'], width, label='2025年', color='lightcoral')
        
        ax1.set_xlabel('主播')
        ax1.set_ylabel('人数')
        ax1.set_title('各主播舰长总数年度对比')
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
        ax2.set_xlabel('主播')
        ax2.set_ylabel('变化率(%)')
        ax2.set_title('舰长总数变化率')
        ax2.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
        ax2.bar_label(bars, fmt='%.1f%%', padding=3)
        
        # 3. 等级结构饼图 - 2024年
        ax3 = axes[1, 0]
        level_data_2024 = comparison_df[comparison_df['舰长等级'] != '总计'].groupby('舰长等级')['2024年数量'].sum()
        ax3.pie(level_data_2024, labels=level_data_2024.index, autopct='%1.1f%%',
               colors=[self.colors['总督'], self.colors['提督'], self.colors['舰长']])
        ax3.set_title('2024年舰长等级整体分布')
        
        # 4. 等级结构饼图 - 2025年
        ax4 = axes[1, 1]
        level_data_2025 = comparison_df[comparison_df['舰长等级'] != '总计'].groupby('舰长等级')['2025年数量'].sum()
        ax4.pie(level_data_2025, labels=level_data_2025.index, autopct='%1.1f%%',
               colors=[self.colors['总督'], self.colors['提督'], self.colors['舰长']])
        ax4.set_title('2025年舰长等级整体分布')
        
        plt.suptitle('A-SOUL 生日会数据年度对比分析', fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return fig
    
    def create_support_pattern_chart(self, pattern_df: pd.DataFrame, save_path: str = None):
        """创建支持模式分析图"""
        fig, axes = plt.subplots(1, 2, figsize=(15, 6))
        
        # 按年份分组
        for idx, year in enumerate([2024, 2025]):
            ax = axes[idx]
            year_data = pattern_df[pattern_df['年份'] == year]
            
            # 按类型分组统计
            type_summary = year_data.groupby('类型')['用户数'].sum()
            
            # 创建饼图
            colors_map = {'单推': '#FFB6C1', '双推': '#DDA0DD', '全推': '#98FB98'}
            colors_list = [colors_map[t] for t in type_summary.index]
            
            wedges, texts, autotexts = ax.pie(type_summary, labels=type_summary.index, 
                                              autopct='%1.1f%%', colors=colors_list,
                                              explode=[0.05, 0.05, 0.05])
            
            # 添加具体数字
            for i, (wedge, text, autotext) in enumerate(zip(wedges, texts, autotexts)):
                autotext.set_text(f'{type_summary.iloc[i]}\n({autotext.get_text()})')
            
            ax.set_title(f'{year}年支持模式分布', fontsize=14, fontweight='bold')
        
        plt.suptitle('用户支持模式分析', fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return fig
    
    def create_migration_sankey(self, migration_data: List[Dict], save_path: str = None):
        """创建用户迁移桑基图（简化版条形图）"""
        fig, ax = plt.subplots(figsize=(12, 8))
        
        if not migration_data:
            ax.text(0.5, 0.5, '无迁移数据', ha='center', va='center', fontsize=14)
            return fig
        
        # 转换为DataFrame
        migration_df = pd.DataFrame(migration_data)
        
        # 创建条形图
        labels = [f"{row['从']} → {row['到']}" for _, row in migration_df.iterrows()]
        values = migration_df['迁移用户数'].values
        
        colors_map = {
            '嘉然': '#FF6B6B',
            '乃琳': '#B19CD9',
            '贝拉': '#87CEEB'
        }
        
        bar_colors = []
        for label in labels:
            from_streamer = label.split(' → ')[0]
            bar_colors.append(colors_map.get(from_streamer, '#999999'))
        
        bars = ax.barh(labels, values, color=bar_colors, alpha=0.7)
        
        ax.set_xlabel('迁移用户数', fontsize=12)
        ax.set_title('2024-2025年用户主播间迁移情况', fontsize=14, fontweight='bold')
        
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
        ax1.set_xlabel('忠诚度评分')
        ax1.set_ylabel('用户数')
        ax1.set_title('用户忠诚度评分分布')
        ax1.axvline(loyalty_df['忠诚度评分'].median(), color='red', 
                   linestyle='dashed', linewidth=2, label=f'中位数: {loyalty_df["忠诚度评分"].median():.1f}')
        ax1.legend()
        
        # 2. 支持主播数分布
        ax2 = axes[0, 1]
        support_count = loyalty_df['支持主播数'].value_counts().sort_index()
        ax2.bar(support_count.index, support_count.values, color=['#FFB6C1', '#DDA0DD', '#98FB98'])
        ax2.set_xlabel('支持主播数')
        ax2.set_ylabel('用户数')
        ax2.set_title('用户支持主播数分布')
        ax2.set_xticks([1, 2, 3])
        
        for i, v in enumerate(support_count.values):
            ax2.text(support_count.index[i], v, str(v), ha='center', va='bottom')
        
        # 3. 平均舰长等级分布
        ax3 = axes[1, 0]
        ax3.hist(loyalty_df['平均舰长等级'], bins=20, color='coral', edgecolor='black', alpha=0.7)
        ax3.set_xlabel('平均舰长等级')
        ax3.set_ylabel('用户数')
        ax3.set_title('用户平均舰长等级分布')
        ax3.set_xticks([1, 1.5, 2, 2.5, 3])
        ax3.set_xticklabels(['1.0\n(总督)', '1.5', '2.0\n(提督)', '2.5', '3.0\n(舰长)'])
        
        # 4. TOP20忠诚用户
        ax4 = axes[1, 1]
        top20 = loyalty_df.head(20)
        
        # 创建简化的条形图
        y_pos = np.arange(len(top20))
        ax4.barh(y_pos, top20['忠诚度评分'], color='gold', alpha=0.7)
        ax4.set_yticks(y_pos)
        ax4.set_yticklabels([name[:10] + '...' if len(name) > 10 else name 
                            for name in top20['Name']], fontsize=8)
        ax4.set_xlabel('忠诚度评分')
        ax4.set_title('TOP20 忠诚用户')
        ax4.invert_yaxis()
        
        plt.suptitle('用户忠诚度综合分析', fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return fig

if __name__ == "__main__":
    # 测试可视化
    print("可视化模块已创建，请运行主程序生成图表")