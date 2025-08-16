import os
import base64
from datetime import datetime
from io import BytesIO
import matplotlib.pyplot as plt
from data_loader import DataLoader
from basic_analysis import BasicAnalysis
from loyalty_analysis import LoyaltyAnalysis
from cross_streamer_analysis import CrossStreamerAnalysis
from visualization import Visualization

class ReportGenerator:
    """报告生成器类"""
    
    def __init__(self, output_dir: str = 'output'):
        self.output_dir = output_dir
        self.ensure_output_dir()
        
    def ensure_output_dir(self):
        """确保输出目录存在"""
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
        
        # 创建图片子目录
        self.img_dir = os.path.join(self.output_dir, 'images')
        if not os.path.exists(self.img_dir):
            os.makedirs(self.img_dir)
    
    def fig_to_base64(self, fig):
        """将matplotlib图形转换为base64编码"""
        buffer = BytesIO()
        fig.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
        buffer.seek(0)
        img_base64 = base64.b64encode(buffer.getvalue()).decode()
        plt.close(fig)
        return img_base64
    
    def save_figure(self, fig, filename):
        """保存图形文件"""
        filepath = os.path.join(self.img_dir, filename)
        fig.savefig(filepath, dpi=150, bbox_inches='tight')
        plt.close(fig)
        return f"images/{filename}"
    
    def generate_full_report(self):
        """生成完整的分析报告"""
        print("开始生成综合分析报告...")
        
        # 加载数据
        print("正在加载数据...")
        loader = DataLoader()
        data = loader.load_all_data()
        
        # 初始化分析器
        basic_analyzer = BasicAnalysis(data)
        loyalty_analyzer = LoyaltyAnalysis(data)
        cross_analyzer = CrossStreamerAnalysis(data)
        visualizer = Visualization()
        
        # 生成分析结果
        print("正在进行数据分析...")
        
        # 基础统计
        summary_stats = loader.get_summary_stats(data)
        overall_stats = basic_analyzer.get_overall_statistics()
        distribution = basic_analyzer.get_guard_level_distribution()
        yearly_comparison = basic_analyzer.get_yearly_comparison()
        guard_level_summary = basic_analyzer.get_guard_level_summary()
        
        # 忠诚度分析
        retention_rate = loyalty_analyzer.calculate_retention_rate()
        retention_matrix = loyalty_analyzer.get_retention_matrix()
        loyalty_scores = loyalty_analyzer.calculate_loyalty_score()
        core_supporters = loyalty_analyzer.identify_core_supporters(30)
        migration_analysis = loyalty_analyzer.analyze_user_migration()
        
        # 跨主播分析
        common_supporters = cross_analyzer.analyze_common_supporters()
        venn_2024 = cross_analyzer.get_venn_diagram_data(2024)
        venn_2025 = cross_analyzer.get_venn_diagram_data(2025)
        support_pattern_comparison = cross_analyzer.compare_support_patterns_yearly()
        super_fans = cross_analyzer.find_super_fans()
        
        # 生成图表
        print("正在生成可视化图表...")
        
        # 1. 舰长等级分布图
        fig1 = visualizer.create_guard_level_bar_chart(distribution)
        img1_path = self.save_figure(fig1, 'guard_level_distribution.png')
        
        # 2. 续航率热力图
        fig2 = visualizer.create_retention_heatmap(retention_rate)
        img2_path = self.save_figure(fig2, 'retention_heatmap.png')
        
        # 3. 韦恩图
        fig3 = visualizer.create_venn_diagram(venn_2024, 2024)
        img3_path = self.save_figure(fig3, 'venn_2024.png')
        
        fig4 = visualizer.create_venn_diagram(venn_2025, 2025)
        img4_path = self.save_figure(fig4, 'venn_2025.png')
        
        # 4. 年度对比图
        fig5 = visualizer.create_yearly_comparison_chart(yearly_comparison)
        img5_path = self.save_figure(fig5, 'yearly_comparison.png')
        
        # 5. 支持模式图
        fig6 = visualizer.create_support_pattern_chart(common_supporters)
        img6_path = self.save_figure(fig6, 'support_patterns.png')
        
        # 6. 用户迁移图
        if migration_analysis['主播间迁移']:
            fig7 = visualizer.create_migration_sankey(migration_analysis['主播间迁移'])
            img7_path = self.save_figure(fig7, 'user_migration.png')
        else:
            img7_path = None
        
        # 7. 忠诚度分布图
        fig8 = visualizer.create_loyalty_distribution(loyalty_scores)
        img8_path = self.save_figure(fig8, 'loyalty_distribution.png')
        
        # 生成Markdown报告
        print("正在生成Markdown报告...")
        report = self.create_markdown_report(
            summary_stats, overall_stats, distribution, yearly_comparison,
            guard_level_summary, retention_rate, retention_matrix, loyalty_scores,
            core_supporters, migration_analysis, common_supporters,
            venn_2024, venn_2025, support_pattern_comparison, super_fans,
            img1_path, img2_path, img3_path, img4_path, img5_path, 
            img6_path, img7_path, img8_path
        )
        
        # 保存报告
        report_path = os.path.join(self.output_dir, 'analysis_report.md')
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"报告已生成: {report_path}")
        return report_path
    
    def create_markdown_report(self, summary_stats, overall_stats, distribution,
                             yearly_comparison, guard_level_summary, retention_rate,
                             retention_matrix, loyalty_scores, core_supporters,
                             migration_analysis, common_supporters, venn_2024,
                             venn_2025, support_pattern_comparison, super_fans,
                             *image_paths):
        """创建Markdown格式的报告"""
        
        report = f"""# A-SOUL 2024-2025 生日会舰长数据综合分析报告

> 生成时间: {datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')}

## 执行摘要

本报告对A-SOUL三位成员（嘉然、乃琳、贝拉）的2024-2025年生日会舰长数据进行了深入分析。通过对比两年的数据变化，分析用户忠诚度、支持模式以及跨主播支持情况，为了解粉丝群体特征和变化趋势提供数据支持。

### 关键发现

1. **整体规模**: 两年累计覆盖独立用户 {overall_stats['总用户数']} 人
2. **年度变化**: 2024年总舰长数 {overall_stats['2024年总舰长数']}，2025年总舰长数 {overall_stats['2025年总舰长数']}
3. **用户忠诚度**: 平均续航率达到 {retention_rate['续航率(%)'].mean():.1f}%
4. **支持模式**: 存在显著的跨主播支持现象，全员推用户在两年中分别为 {venn_2024['嘉然∩乃琳∩贝拉']} 人和 {venn_2025['嘉然∩乃琳∩贝拉']} 人

---

## 1. 基础数据统计

### 1.1 数据概览

| 指标 | 数值 |
|------|------|
| 总用户数（去重） | {overall_stats['总用户数']} |
| 2024年独立用户数 | {overall_stats['2024年独立用户数']} |
| 2025年独立用户数 | {overall_stats['2025年独立用户数']} |
| 嘉然独立支持者 | {overall_stats['嘉然独立用户数']} |
| 乃琳独立支持者 | {overall_stats['乃琳独立用户数']} |
| 贝拉独立支持者 | {overall_stats['贝拉独立用户数']} |

### 1.2 各主播舰长数据汇总

{summary_stats.to_markdown(index=False)}

### 1.3 舰长等级分布

![舰长等级分布]({image_paths[0]})

从图中可以看出：
- 舰长（3级）占据主体，是支持者的主要构成
- 总督（1级）和提督（2级）虽然人数较少，但代表了核心支持群体
- 各主播的等级结构存在一定差异，反映了不同的粉丝群体特征

---

## 2. 用户忠诚度分析

### 2.1 续航率分析

{retention_rate.to_markdown(index=False)}

![续航率热力图]({image_paths[1]})

**关键洞察**：
- 平均续航率: {retention_rate['续航率(%)'].mean():.1f}%
- 最高续航率: {retention_rate.loc[retention_rate['续航率(%)'].idxmax(), '主播']} ({retention_rate['续航率(%)'].max():.1f}%)
- 新增用户占比较高，显示了持续的新用户获取能力

### 2.2 用户留存矩阵

{retention_matrix.to_markdown(index=False)}

### 2.3 忠诚度分布

![忠诚度分布]({image_paths[7]})

### 2.4 核心支持者（TOP30）

以下是忠诚度评分最高的30位用户：

{core_supporters[['Name', '支持主播数', '支持主播', '支持年数', '平均舰长等级', '忠诚度评分']].head(30).to_markdown(index=False)}

---

## 3. 跨主播支持分析

### 3.1 支持模式统计

{common_supporters.pivot_table(index='支持模式', columns='年份', values='用户数', fill_value=0).to_markdown()}

![支持模式分布]({image_paths[5]})

### 3.2 用户重叠分析（韦恩图）

#### 2024年
![2024年韦恩图]({image_paths[2]})

#### 2025年
![2025年韦恩图]({image_paths[3]})

### 3.3 支持模式年度变化

{support_pattern_comparison.to_markdown(index=False)}

### 3.4 超级粉丝榜（TOP20）

支持多位主播且等级较高的超级粉丝：

{super_fans[['Name', '支持主播数', '活跃年数', '平均等级', '最高等级', '超级粉丝得分']].head(20).to_markdown(index=False)}

---

## 4. 年度趋势分析

### 4.1 年度对比

![年度对比分析]({image_paths[4]})

### 4.2 舰长等级变化趋势

{guard_level_summary.to_markdown(index=False)}

### 4.3 用户迁移分析

"""

        if image_paths[6]:  # 如果有迁移图
            report += f"""
![用户迁移]({image_paths[6]})

"""

        if migration_analysis['主播间迁移']:
            import pandas as pd
            migration_df = pd.DataFrame(migration_analysis['主播间迁移'])
            report += f"""
**主播间迁移详情**：

{migration_df.to_markdown(index=False)}
"""

        report += f"""
---

## 5. 深度洞察与建议

### 5.1 关键发现

1. **用户忠诚度较高**：平均续航率达到 {retention_rate['续航率(%)'].mean():.1f}%，显示了较强的用户粘性

2. **跨主播支持现象明显**：相当比例的用户同时支持多位主播，全员推用户构成了稳定的核心群体

3. **新用户获取能力强**：各主播都保持了良好的新用户增长，平均新增率为 {retention_rate['新增率(%)'].mean():.1f}%

4. **等级结构优化空间**：总督和提督占比相对较低，存在提升空间

### 5.2 趋势展望

基于当前数据分析，预测未来可能的发展趋势：

1. **用户基数稳定增长**：在保持现有续航率的基础上，持续的新用户加入将推动整体规模增长

2. **核心用户群体巩固**：高忠诚度用户群体将继续发挥重要作用

3. **支持模式多元化**：跨主播支持将成为常态，粉丝群体呈现多元化特征

---

## 6. 技术说明

### 数据处理
- 数据源：各主播2024-2025年生日会舰长列表CSV文件
- 处理工具：Python (pandas, numpy, matplotlib, seaborn)
- 分析维度：基础统计、忠诚度分析、跨主播分析、时间序列分析

### 指标说明
- **续航率**：2024年用户在2025年继续支持的比例
- **忠诚度评分**：综合考虑支持年数、主播数量、舰长等级的综合评分
- **超级粉丝得分**：基于多维度支持行为的综合评分

---

## 附录

### 数据质量说明
- 所有数据已进行去重处理
- UID作为唯一用户标识
- Guard Level: 1=总督, 2=提督, 3=舰长

### 生成信息
- 报告生成时间：{datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')}
- 数据统计截止：2025年生日会
- 分析工具版本：1.0.0

---

*本报告由自动化分析系统生成，如有疑问请联系数据分析团队*
"""
        
        return report

if __name__ == "__main__":
    # 生成报告
    generator = ReportGenerator()
    report_path = generator.generate_full_report()
    print(f"报告已生成: {report_path}")