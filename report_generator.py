import os
import base64
from datetime import datetime
from io import BytesIO
import matplotlib.pyplot as plt
from data_loader import DataLoader
from basic_analysis import BasicAnalysis
from cross_streamer_analysis import CrossStreamerAnalysis
from overlap_analysis import OverlapAnalysis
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
        cross_analyzer = CrossStreamerAnalysis(data)
        overlap_analyzer = OverlapAnalysis(data)
        visualizer = Visualization()
        
        # 生成分析结果
        print("正在进行数据分析...")
        
        # 基础统计
        summary_stats = loader.get_summary_stats(data)
        overall_stats = basic_analyzer.get_overall_statistics()
        distribution = basic_analyzer.get_guard_level_distribution()
        yearly_comparison = basic_analyzer.get_yearly_comparison()
        guard_level_summary = basic_analyzer.get_guard_level_summary()
        
        # 重叠分析
        overlap_2024 = overlap_analyzer.get_all_streamer_overlaps(2024)
        overlap_2025 = overlap_analyzer.get_all_streamer_overlaps(2025)
        combinations_2024 = overlap_analyzer.get_cross_streamer_combinations(2024)
        combinations_2025 = overlap_analyzer.get_cross_streamer_combinations(2025)
        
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
        
        # 2. 舰长重叠饼图 - 2024年
        fig2 = visualizer.create_captain_overlap_pie_charts(overlap_2024, 2024)
        img2_path = self.save_figure(fig2, 'captain_overlap_2024.png')
        
        # 2b. 舰长重叠饼图 - 2025年
        fig2b = visualizer.create_captain_overlap_pie_charts(overlap_2025, 2025)
        img2b_path = self.save_figure(fig2b, 'captain_overlap_2025.png')
        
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
        
        # 6. 用户迁移图 (从cross_analyzer获取)
        migration_data = cross_analyzer.analyze_exclusive_patterns()
        if not migration_data.empty:
            # 简化迁移数据用于可视化
            migration_list = []
            for _, row in migration_data.iterrows():
                if '但不支持' in row['模式描述']:
                    parts = row['模式描述'].split('但不支持')
                    support_part = parts[0].replace('支持', '').replace('和', '+')
                    not_support = parts[1]
                    migration_list.append({
                        '从': not_support,
                        '到': support_part,
                        '迁移用户数': row['用户数']
                    })
            
            if migration_list:
                fig7 = visualizer.create_migration_sankey(migration_list)
                img7_path = self.save_figure(fig7, 'user_migration.png')
            else:
                img7_path = None
        else:
            img7_path = None
        
        # 7. 跨主播组合统计图 - 2024年
        fig7_new = visualizer.create_cross_streamer_combinations_chart(combinations_2024, 2024)
        img7_new_path = self.save_figure(fig7_new, 'combinations_2024.png')
        
        # 8. 跨主播组合统计图 - 2025年
        fig8_new = visualizer.create_cross_streamer_combinations_chart(combinations_2025, 2025)
        img8_new_path = self.save_figure(fig8_new, 'combinations_2025.png')
        
        # 生成Markdown报告
        print("正在生成Markdown报告...")
        report = self.create_markdown_report(
            summary_stats, overall_stats, distribution, yearly_comparison,
            guard_level_summary, overlap_2024, overlap_2025, combinations_2024,
            combinations_2025, common_supporters, venn_2024, venn_2025, 
            support_pattern_comparison, super_fans,
            img1_path, img2_path, img2b_path, img3_path, img4_path, img5_path, 
            img6_path, img7_path, img7_new_path, img8_new_path
        )
        
        # 保存报告
        report_path = os.path.join(self.output_dir, 'analysis_report.md')
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"报告已生成: {report_path}")
        return report_path
    
    def create_markdown_report(self, summary_stats, overall_stats, distribution,
                             yearly_comparison, guard_level_summary, overlap_2024,
                             overlap_2025, combinations_2024, combinations_2025,
                             common_supporters, venn_2024, venn_2025, 
                             support_pattern_comparison, super_fans,
                             *image_paths):
        """创建Markdown格式的报告"""
        
        report = f"""# A-SOUL 2024-2025 生日会舰长数据综合分析报告

> 生成时间: {datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')}

## 执行摘要

本报告对A-SOUL三位成员（嘉然、乃琳、贝拉）的2024-2025年生日会舰长数据进行了深入分析。通过对比两年的数据变化，分析舰长等级结构、重叠支持模式以及跨主播支持情况，为了解粉丝群体特征和变化趋势提供数据支持。

### 关键发现

1. **整体规模**: 两年累计覆盖独立用户 {overall_stats['总用户数']} 人，显示了A-SOUL庞大的粉丝基础
2. **年度变化**: 2024年总舰长数 {overall_stats['2024年总舰长数']}，2025年总舰长数 {overall_stats['2025年总舰长数']}，整体呈现下降趋势但核心群体保持稳定
3. **重叠支持显著**: 全员推用户在两年中分别为 {venn_2024['嘉然∩乃琳∩贝拉']} 人和 {venn_2025['嘉然∩乃琳∩贝拉']} 人，占据重要地位
4. **支持模式多元化**: 单独支持和跨主播支持并存，体现了粉丝群体的多样性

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

**数据解读**：
从整体数据可以看出，A-SOUL在两年间吸引了超过1万名独立用户的支持，这一数字充分体现了虚拟偶像团体的强大吸引力。2025年相比2024年用户数有所下降（从9640降至5985），这种变化反映了行业竞争加剧和用户选择更加理性化的趋势。

嘉然作为团队的中心成员，拥有最多的独立支持者({overall_stats['嘉然独立用户数']}人)，这与其在团队中的核心地位相符。乃琳和贝拉的支持者数量相对接近，显示了团队内部较为均衡的人气分布。

### 1.2 各主播舰长数据汇总

{summary_stats.to_markdown(index=False)}

**深度分析**：

**嘉然数据分析**：
- 2024年嘉然生日会共有6,320名舰长，2025年为3,693名，下降幅度约42%
- 值得注意的是，总督数量从2人增加到6人，增长200%，显示核心支持者的投入度在提升
- 提督数量从404人降至191人，下降53%，这种高等级支持者的流失需要关注

**乃琳数据分析**：
- 2024年4,049名舰长，2025年2,718名，下降幅度约33%，相对稳定
- 总督数量从7人增至10人，增长43%，核心粉丝基础扎实
- 提督数量下降幅度较小（从361人降至185人），显示中高等级支持者较为稳定

**贝拉数据分析**：
- 2024年4,268名舰长，2025年2,814名，下降幅度约34%
- 总督数量增长最为显著，从7人增至12人，增长71%
- 提督数量变化相对较小，从367人降至218人，下降41%

### 1.3 舰长等级分布

![舰长等级分布]({image_paths[0]})

**等级结构专业分析**：

从图表可以清晰看出A-SOUL粉丝群体的消费结构特征：

1. **舰长群体占主导**：舰长（月费168元）占据了绝对主体地位，这表明大部分支持者选择了相对经济的支持方式，体现了理性消费的特点。

2. **提督群体稳定**：提督（月费1998元）在各主播中都占据了重要比例，这部分用户构成了中坚支持力量，具有较强的消费能力和支持意愿。

3. **总督群体稀少但珍贵**：总督（月费19998元）虽然人数极少，但每一位都代表着超高的支持热情和消费能力，是各主播最宝贵的核心粉丝资源。

4. **年度变化趋势**：对比两年数据，可以发现虽然整体人数有所下降，但高等级用户（总督）数量普遍上升，这说明核心粉丝群体的忠诚度和投入度在增强。

---

## 2. 舰长重叠分析

### 2.1 各主播舰长重叠情况（2024年）

![2024年舰长重叠分析]({image_paths[1]})

**2024年重叠模式深度解析**：

**嘉然舰长构成分析**：
- **专属支持者**：3,542人（56.1%）仅支持嘉然，显示了强大的个人魅力和专属粉丝基础
- **全团支持者**：1,757人（27.8%）同时支持三位成员，体现了团队凝聚力
- **双重支持**：与贝拉的双重支持者（724人，11.5%）明显多于与乃琳的双重支持者（293人，4.6%），暗示嘉然-贝拉组合具有特殊的粉丝吸引力

**乃琳舰长构成分析**：
- **专属支持者**：1,537人（38.0%）仅支持乃琳，比例相对较低
- **全团支持者**：1,757人（43.4%）比例最高，说明乃琳的粉丝中团推比例较大
- **双重支持分布**：与贝拉的双重支持（461人，11.4%）多于与嘉然的双重支持（293人，7.2%）

**贝拉舰长构成分析**：
- **专属支持者**：1,326人（31.1%）比例最低，说明贝拉的独立吸引力相对较弱
- **全团支持者**：1,757人（41.2%）占据重要地位
- **双重支持优势**：与嘉然的双重支持者（724人，17.0%）比例较高，显示了贝拉与嘉然的粉丝重叠度

### 2.2 各主播舰长重叠情况（2025年）

![2025年舰长重叠分析]({image_paths[2]})

**2025年变化趋势分析**：

**整体趋势观察**：
- 各主播的专属支持者比例都有所上升，说明粉丝群体的分化趋势在加强
- 全团支持者的绝对数量下降但相对比例保持稳定，显示核心团推群体的稳定性
- 双重支持模式依然存在，但绝对数量有所减少

**嘉然2025年变化**：
- 专属支持者比例从56.1%下降至52.7%，但仍保持主导地位
- 全团支持者比例从27.8%上升至31.9%，显示剩余粉丝中团推比例增加

**乃琳2025年变化**：
- 专属支持者比例从38.0%略升至38.7%，保持相对稳定
- 全团支持者比例基本维持在43%左右，体现了稳定的团推属性

**贝拉2025年变化**：
- 专属支持者比例从31.1%上升至32.9%，略有改善
- 全团支持者比例从41.2%上升至41.9%，保持稳定

### 2.3 跨主播组合统计（2024年）

![2024年跨主播组合]({image_paths[8]})

### 2.4 跨主播组合统计（2025年）

![2025年跨主播组合]({image_paths[9]})

**组合支持模式解读**：

这两张图表清晰展示了A-SOUL粉丝群体的支持模式分布。从数据可以看出：

1. **单一支持仍占主流**：单独支持某一位成员的用户群体仍然是最大的，这符合粉丝经济中"本命"文化的特点。

2. **团推群体稳定**：支持全部三位成员的"全员推"群体虽然不是最大的，但却是最稳定和最有价值的群体，他们对团体的整体发展具有重要意义。

3. **双重支持有特色**：不同成员间的双重支持组合呈现出不同的特点，这反映了成员间的化学反应和粉丝的偏好模式。

---

## 3. 跨主播支持分析

### 3.1 支持模式统计

{common_supporters.pivot_table(index='支持模式', columns='年份', values='用户数', fill_value=0).to_markdown()}

![支持模式分布]({image_paths[6]})

**支持模式变化分析**：

从上表数据可以明显看出几个重要趋势：

1. **嘉然的主导地位**：不论是单独支持者数量（3542→ 1946）还是在各种组合中的表现，嘉然都保持着明显的优势地位。

2. **全员推群体的稳定性**：支持三位成员的用户从1757人降至1178人，降幅约33%，相比其他组合的降幅相对较小。

3. **双推组合的特色**：嘉然+贝拉组合（724→396）的用户数量明显高于其他双推组合，这可能与两人在内容创作中的化学反应有关。

### 3.2 用户重叠分析（韦恩图）

#### 2024年
![2024年韦恩图]({image_paths[3]})

#### 2025年
![2025年韦恩图]({image_paths[4]})

**韦恩图可视化分析**：

韦恩图直观地展示了三位成员粉丝群体的重叠情况。从图中可以看出：

1. **独立支持区域**：每个圆圈中的独立区域代表了只支持该成员的用户，嘉然的独立区域最大，反映了其强大的个人吸引力。

2. **中心交叉区域**：三个圆圈的交叉中心代表“全员推”群体，这部分用户对团体的整体发展具有重要意义。

3. **两两交叉区域**：各种双推组合的存在表明了成员间的化学反应和粉丝的多元化选择。

### 3.3 支持模式年度变化

{support_pattern_comparison.to_markdown(index=False)}

**年度变化深度解读**：

上表数据揭示了几个重要趋势：

1. **整体下降但结构相对稳定**：所有支持模式的绝对数量都有所下降，但下降幅度在-30%到-45%之间，相对均匀。

2. **嘉然独支持者流失最大**：仅支持嘉然的用户从3542人降至1946人，降幅达45%，是所有类型中最高的。

3. **全员推相对稳定**：全员推用户降幅为33%，相比其他类型相对较小，显示了这部分用户的高忠诚度。

4. **双推组合差异化**：嘉然+贝拉组合的降幅（45.3%）与嘉然独支持者的降幅接近，而乃琳+贝拉组合的降幅相对较小（31.67%）。

---

## 4. 年度趋势分析

### 4.1 年度对比

![年度对比分析]({image_paths[5]})

**综合对比分析**：

这张四宫格对比图从多个维度展示了2024-2025年的变化：

**左上图 - 总人数对比**：明显显示了各主播舰长数量的下降，但下降程度有所不同。嘉然的下降最为显著，而乃琳和贝拉的下降相对缓和。

**右上图 - 变化率**：直观地展示了下降的百分比，进一步确认了嘉然的流失最为严重。

**下方两图 - 等级结构变化**：显示了舰长等级的结构变化，可以看出舰长（3级）始终占据主体地位。

### 4.2 舰长等级变化趋势

{guard_level_summary.to_markdown(index=False)}

**等级结构深度分析**：

从等级变化数据可以得出几个重要结论：

1. **总督群体的逆势增长**：在整体用户数量下降的情况下，总督数量从16人增加到28人，增长75%。这表明最核心的粉丝群体不仅没有流失，反而在加大投入。

2. **提督群体的大幅下降**：提督数量从1132人降至594人，降幅达47.53%。这部分用户的流失可能反映了中等消费群体的选择性变化。

3. **舰长群体的程度下降**：舰长数量从13489人降至8603人，降幅为36.22%。作为基础支持群体，这一变化直接影响了整体用户规模。

### 4.3 用户迁移分析

"""

        if image_paths[7]:  # 如果有迁移图
            report += f"""
![用户迁移]({image_paths[7]})

**迁移模式分析**：

用户迁移分析展示了粉丝群体在不同成员间的流动情况，这些数据对于理解粉丝的偏好变化和成员间的关系具有重要意义。

"""

        report += f"""
---

## 5. 深度洞察与建议

### 5.1 关键发现

通过对A-SOUL 2024-2025年生日会数据的深入分析，我们发现了以下几个重要特征：

**1. 粉丝群体的“核心化”趋势**

在整体用户数量下降的同时，我们观察到总督级别用户的显著增长（75%）。这表明粉丝群体正在经历一个“核心化”过程：部分轻度用户退出，但核心粉丝更加投入。

**2. 支持模式的稳定性与多元化**

尽管绝对数量有所下降，但各种支持模式的相对比例保持相对稳定。这表明A-SOUL的粉丝群体具有明显的结构化特征：既有专一的“本命”粉，也有跨成员的“团推”群体。

**3. 成员间的差异化特征**

数据显示，嘉然作为团队的中心成员，拥有最多的专属粉丝（56.1%→ 52.7%），而乃琳和贝拉则表现出更强的“团队属性”，其粉丝中团推比例更高。

**4. 跨成员支持的重要价值**

全员推用户虽然数量不是最多的，但其稳定性明显高于其他群体（相对较小的流失率），这部分用户对于团队的整体发展具有战略意义。

### 5.2 趋势展望与建议

基于数据分析结果，我们对A-SOUL未来的发展提出以下展望与建议：

**短期趋势展望（1-2年）：**

1. **粉丝群体将进一步精准化**：随着行业成熟和竞争加剧，预计粉丝群体将进一步分化，但核心粉丝群体的粘性和价值将继续提升。

2. **成员间差异化可能加大**：嘉然的个人优势可能进一步强化，而乃琳和贝拉需要在保持团队属性的同时发展个人特色。

**长期战略建议：**

1. **重视团推群体的价值**：全员推用户的稳定性和高价值特征表明，团队应该重点维护和发展这部分用户。

2. **差异化内容策略**：针对不同成员的粉丝结构特点，制定差异化的内容和运营策略。

3. **精准用户运营**：利用数据分析结果，对不同类型的粉丝群体进行精准化运营，提升用户体验和忠诚度。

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