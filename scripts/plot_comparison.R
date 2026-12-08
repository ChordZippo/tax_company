# 2025-2026 A股补税对比分析 - R可视化脚本
# 输出：7张PNG图表

library(ggplot2)
library(dplyr)
library(tidyr)
library(scales)
library(RColorBrewer)
library(showtext)

# 中文字体设置
showtext_auto()
font_add("PingFang", "/System/Library/Fonts/PingFang.ttc")  # 苹方

setwd("/Users/datamine/Desktop/个人web")

# 读取数据
d25 <- read.csv("data_2025_for_R.csv", fileEncoding = "UTF-8-BOM")
d26 <- read.csv("data_2026_for_R.csv", fileEncoding = "UTF-8-BOM")

d25$year <- "2025"
d26$year <- "2026"

# 取月份数字
d25$month_num <- as.numeric(gsub("月", "", d25$month))
d26$month_num <- as.numeric(gsub("月", "", d26$month))

# 转亿元
d25$amount_yi <- d25$amount_wan / 10000
d26$amount_yi <- d26$amount_wan / 10000

# 配色
c25 <- "#E67E22"
c26 <- "#3498DB"
colors_25_26 <- c("2025" = c25, "2026" = c26)

# ============================================================
# 图1: 核心指标对比面板 (4 panels)
# ============================================================
df_summary <- data.frame(
  metric = c("公告公司数", "补税总额(亿元)", "亿元级公司", "最大单笔(亿元)"),
  `2025` = c(73, round(sum(d25$amount_yi), 1), 3, round(max(d25$amount_yi), 2)),
  `2026` = c(85, round(sum(d26$amount_yi), 1), 16, round(max(d26$amount_yi), 2)),
  check.names = FALSE
)

df_summary_long <- df_summary %>%
  pivot_longer(cols = -metric, names_to = "year", values_to = "value")

p1 <- ggplot(df_summary_long, aes(x = metric, y = value, fill = year)) +
  geom_col(position = position_dodge(width = 0.7), width = 0.6) +
  geom_text(aes(label = value), 
            position = position_dodge(width = 0.7), 
            vjust = -0.3, size = 4.5, fontface = "bold") +
  scale_fill_manual(values = colors_25_26) +
  labs(title = "2025 vs 2026 H1 核心指标对比",
       subtitle = "2026年仅上半年已全面超越2025全年",
       x = "", y = "", fill = "年份") +
  theme_minimal(base_family = "PingFang", base_size = 14) +
  theme(plot.title = element_text(face = "bold", size = 18, hjust = 0.5),
        plot.subtitle = element_text(size = 12, hjust = 0.5, color = "gray40"),
        axis.text.x = element_text(size = 13),
        legend.position = "top")

ggsave("R_01_核心指标对比.png", p1, width = 12, height = 7, dpi = 150)
cat("✅ 图1: 核心指标对比\n")

# ============================================================
# 图2: 各月补税公司数量对比 (双柱)
# ============================================================
monthly_count <- bind_rows(
  d25 %>% group_by(month_num) %>% summarise(count = n(), year = "2025"),
  d26 %>% group_by(month_num) %>% summarise(count = n(), year = "2026")
) %>% complete(month_num = 1:12, year, fill = list(count = 0))

p2 <- ggplot(monthly_count, aes(x = month_num, y = count, fill = year)) +
  geom_col(position = position_dodge(width = 0.7), width = 0.6) +
  geom_text(aes(label = ifelse(count > 0, count, "")), 
            position = position_dodge(width = 0.7), 
            vjust = -0.3, size = 3.5) +
  scale_x_continuous(breaks = 1:12, labels = paste0(1:12, "月")) +
  scale_fill_manual(values = colors_25_26) +
  labs(title = "各月补税公告公司数量对比",
       subtitle = "2026年6月爆发式增长（25家），而2025年12月为高峰（19家）",
       x = "", y = "公司数", fill = "年份") +
  theme_minimal(base_family = "PingFang", base_size = 13) +
  theme(plot.title = element_text(face = "bold", size = 17, hjust = 0.5),
        plot.subtitle = element_text(size = 11, hjust = 0.5, color = "gray40"),
        legend.position = "top")

ggsave("R_02_各月公司数对比.png", p2, width = 12, height = 6.5, dpi = 150)
cat("✅ 图2: 各月公司数对比\n")

# ============================================================
# 图3: 各月补税金额对比 (只有2025覆盖全年)
# ============================================================
monthly_amount <- bind_rows(
  d25 %>% group_by(month_num) %>% summarise(amount = sum(amount_yi), year = "2025"),
  d26 %>% group_by(month_num) %>% summarise(amount = sum(amount_yi), year = "2026")
) %>% complete(month_num = 1:12, year, fill = list(amount = 0))

p3 <- ggplot(monthly_amount, aes(x = month_num, y = amount, fill = year)) +
  geom_col(position = position_dodge(width = 0.7), width = 0.6) +
  geom_text(aes(label = ifelse(amount > 0, round(amount, 1), "")), 
            position = position_dodge(width = 0.7), 
            vjust = -0.3, size = 3.2) +
  scale_x_continuous(breaks = 1:12, labels = paste0(1:12, "月")) +
  scale_fill_manual(values = colors_25_26) +
  labs(title = "各月补税金额对比（亿元）",
       subtitle = "2026年6月单月补税34.2亿元，相当于2025全年(19.7亿)的1.7倍",
       x = "", y = "补税金额（亿元）", fill = "年份") +
  theme_minimal(base_family = "PingFang", base_size = 13) +
  theme(plot.title = element_text(face = "bold", size = 17, hjust = 0.5),
        plot.subtitle = element_text(size = 11, hjust = 0.5, color = "gray40"),
        legend.position = "top")

ggsave("R_03_各月金额对比.png", p3, width = 12, height = 6.5, dpi = 150)
cat("✅ 图3: 各月金额对比\n")

# ============================================================
# 图4: 两年金额分级分布对比 (堆叠柱)
# ============================================================
calc_level <- function(amt_yi) {
  if (amt_yi >= 10) return(">10亿")
  if (amt_yi >= 5) return("5-10亿")
  if (amt_yi >= 1) return("1-5亿")
  if (amt_yi >= 0.1) return("千万级")
  return("百万级")
}

d25$level <- sapply(d25$amount_yi, calc_level)
d26$level <- sapply(d26$amount_yi, calc_level)

level_order <- c("百万级", "千万级", "1-5亿", "5-10亿", ">10亿")

level_counts <- bind_rows(
  d25 %>% group_by(level) %>% summarise(count = n(), year = "2025"),
  d26 %>% group_by(level) %>% summarise(count = n(), year = "2026")
) %>% mutate(level = factor(level, levels = level_order)) %>%
  complete(level, year, fill = list(count = 0))

p4 <- ggplot(level_counts, aes(x = year, y = count, fill = level)) +
  geom_col(position = position_fill(), width = 0.5) +
  geom_text(aes(label = ifelse(count > 0, count, "")), 
            position = position_fill(vjust = 0.5), size = 4.5, color = "white", fontface = "bold") +
  scale_fill_manual(values = c("百万级" = "#95A5A6", "千万级" = "#F39C12", 
                                "1-5亿" = "#E74C3C", "5-10亿" = "#C0392B", ">10亿" = "#7B241C")) +
  scale_y_continuous(labels = percent_format()) +
  labs(title = "补税金额分级分布对比",
       subtitle = "2026年亿元级以上公司占比从4%飙升至19%",
       x = "", y = "占比", fill = "金额级别") +
  theme_minimal(base_family = "PingFang", base_size = 14) +
  theme(plot.title = element_text(face = "bold", size = 17, hjust = 0.5),
        plot.subtitle = element_text(size = 11, hjust = 0.5, color = "gray40"),
        legend.position = "right")

ggsave("R_04_金额分级对比.png", p4, width = 10, height = 7, dpi = 150)
cat("✅ 图4: 金额分级对比\n")

# ============================================================
# 图5: 2025 vs 2026 Top10 对比 (水平柱)
# ============================================================
top10_25 <- d25 %>% arrange(desc(amount_yi)) %>% slice_head(n = 10) %>%
  mutate(name_label = paste0(name, "(", code, ")"),
         name_label = factor(name_label, levels = rev(name_label)))

top10_26 <- d26 %>% arrange(desc(amount_yi)) %>% slice_head(n = 10) %>%
  mutate(name_label = paste0(name, "(", code, ")"),
         name_label = factor(name_label, levels = rev(name_label)))

p5a <- ggplot(top10_25, aes(x = amount_yi, y = name_label)) +
  geom_col(fill = c25, width = 0.6) +
  geom_text(aes(label = paste0(round(amount_yi, 2), "亿")), 
            hjust = -0.1, size = 3.8) +
  scale_x_continuous(expand = expansion(mult = c(0, 0.2))) +
  labs(title = "2025 Top10 补税金额",
       x = "亿元", y = "") +
  theme_minimal(base_family = "PingFang", base_size = 12) +
  theme(plot.title = element_text(face = "bold", size = 15, hjust = 0.5, color = c25),
        panel.grid.major.y = element_blank())

p5b <- ggplot(top10_26, aes(x = amount_yi, y = name_label)) +
  geom_col(fill = c26, width = 0.6) +
  geom_text(aes(label = paste0(round(amount_yi, 2), "亿")), 
            hjust = -0.1, size = 3.8) +
  scale_x_continuous(expand = expansion(mult = c(0, 0.2))) +
  labs(title = "2026 Top10 补税金额",
       x = "亿元", y = "") +
  theme_minimal(base_family = "PingFang", base_size = 12) +
  theme(plot.title = element_text(face = "bold", size = 15, hjust = 0.5, color = c26),
        panel.grid.major.y = element_blank())

library(patchwork)
p5 <- p5a + p5b + plot_annotation(
  title = "2025 vs 2026 Top10 补税公司对比",
  subtitle = "2026年Top10门槛达2.5亿元，2025年仅为0.1亿元",
  theme = theme(text = element_text(family = "PingFang"),
                plot.title = element_text(face = "bold", size = 17, hjust = 0.5),
                plot.subtitle = element_text(size = 11, hjust = 0.5, color = "gray40"))
)

ggsave("R_05_Top10对比.png", p5, width = 16, height = 9, dpi = 150)
cat("✅ 图5: Top10对比\n")

# ============================================================
# 图6: 2025 行业分布饼图 (按金额分级)
# ============================================================
# 按金额分4档
d25$tier <- cut(d25$amount_yi, 
                breaks = c(0, 0.1, 1, 5, Inf),
                labels = c("百万级(<0.1亿)", "千万级(0.1-1亿)", "亿元级(1-5亿)", "超大额(>5亿)"),
                right = FALSE)

d25_tier <- d25 %>% group_by(tier) %>% 
  summarise(count = n(), amount = sum(amount_yi)) %>%
  mutate(pct = count / sum(count) * 100,
         label = paste0(tier, "\n", count, "家\n", round(amount, 1), "亿"))

p6 <- ggplot(d25_tier, aes(x = "", y = count, fill = tier)) +
  geom_bar(stat = "identity", width = 1) +
  coord_polar("y", start = 0) +
  geom_text(aes(label = label), position = position_stack(vjust = 0.5), size = 4, lineheight = 0.9) +
  scale_fill_brewer(palette = "OrRd") +
  labs(title = "2025年补税金额分级分布",
       subtitle = paste0("共73家，合计", round(sum(d25$amount_yi), 1), "亿元"),
       fill = "") +
  theme_void(base_size = 13) +
  theme(text = element_text(family = "PingFang"),
        plot.title = element_text(face = "bold", size = 16, hjust = 0.5),
        plot.subtitle = element_text(size = 12, hjust = 0.5, color = "gray40"),
        legend.position = "bottom")

ggsave("R_06_2025分级饼图.png", p6, width = 10, height = 8, dpi = 150)
cat("✅ 图6: 2025分级饼图\n")

# ============================================================
# 图7: 2026 行业分布饼图 (按金额分级)
# ============================================================
d26$tier <- cut(d26$amount_yi, 
                breaks = c(0, 0.1, 1, 5, 10, Inf),
                labels = c("百万级", "千万级", "1-5亿", "5-10亿", ">10亿"),
                right = FALSE)

d26_tier <- d26 %>% group_by(tier) %>% 
  summarise(count = n(), amount = sum(amount_yi)) %>%
  mutate(pct = count / sum(count) * 100,
         label = paste0(tier, "\n", count, "家\n", round(amount, 1), "亿"))

p7 <- ggplot(d26_tier, aes(x = "", y = count, fill = tier)) +
  geom_bar(stat = "identity", width = 1) +
  coord_polar("y", start = 0) +
  geom_text(aes(label = label), position = position_stack(vjust = 0.5), size = 4, lineheight = 0.9) +
  scale_fill_brewer(palette = "Blues") +
  labs(title = "2026年补税金额分级分布",
       subtitle = paste0("共85家，合计", round(sum(d26$amount_yi), 1), "亿元"),
       fill = "") +
  theme_void(base_size = 13) +
  theme(text = element_text(family = "PingFang"),
        plot.title = element_text(face = "bold", size = 16, hjust = 0.5),
        plot.subtitle = element_text(size = 12, hjust = 0.5, color = "gray40"),
        legend.position = "bottom")

ggsave("R_07_2026分级饼图.png", p7, width = 10, height = 8, dpi = 150)
cat("✅ 图7: 2026分级饼图\n")

# ============================================================
# 图8: 2025月度分布 - 家数+金额双轴
# ============================================================
d25_month <- d25 %>% group_by(month_num) %>% 
  summarise(count = n(), amount = sum(amount_yi)) %>%
  complete(month_num = 1:12, fill = list(count = 0, amount = 0))

p8 <- ggplot(d25_month, aes(x = month_num)) +
  geom_col(aes(y = count), fill = c25, alpha = 0.7, width = 0.6) +
  geom_line(aes(y = amount / 5), color = "#C0392B", size = 1.2) +
  geom_point(aes(y = amount / 5), color = "#C0392B", size = 3) +
  geom_text(aes(y = amount / 5, label = round(amount, 1)), 
            vjust = -0.8, color = "#C0392B", size = 3.5) +
  scale_x_continuous(breaks = 1:12, labels = paste0(1:12, "月")) +
  scale_y_continuous(
    name = "公司数",
    sec.axis = sec_axis(~ . * 5, name = "补税金额（亿元）")
  ) +
  labs(title = "2025年各月补税分布",
       subtitle = "下半年（10-12月）占全年补税总量的83%",
       x = "") +
  theme_minimal(base_family = "PingFang", base_size = 13) +
  theme(plot.title = element_text(face = "bold", size = 16, hjust = 0.5, color = c25),
        plot.subtitle = element_text(size = 11, hjust = 0.5, color = "gray40"),
        axis.title.y.left = element_text(color = c25),
        axis.title.y.right = element_text(color = "#C0392B"))

ggsave("R_08_2025月度分布.png", p8, width = 12, height = 6, dpi = 150)
cat("✅ 图8: 2025月度分布\n")

# ============================================================
# 图9: 2026月度分布 - 双轴
# ============================================================
d26_month <- d26 %>% group_by(month_num) %>% 
  summarise(count = n(), amount = sum(amount_yi)) %>%
  complete(month_num = 1:12, fill = list(count = 0, amount = 0))

p9 <- ggplot(d26_month, aes(x = month_num)) +
  geom_col(aes(y = count), fill = c26, alpha = 0.7, width = 0.6) +
  geom_line(aes(y = amount / 10), color = "#2E86C1", size = 1.2) +
  geom_point(aes(y = amount / 10), color = "#2E86C1", size = 3) +
  geom_text(aes(y = amount / 10, label = round(amount, 1)), 
            vjust = -0.8, color = "#2E86C1", size = 3.5) +
  scale_x_continuous(breaks = 1:12, labels = paste0(1:12, "月")) +
  scale_y_continuous(
    name = "公司数",
    sec.axis = sec_axis(~ . * 10, name = "补税金额（亿元）")
  ) +
  labs(title = "2026年各月补税分布（1-7月）",
       subtitle = "6月集中爆发：25家公司、34.2亿元，居两年各月之首",
       x = "") +
  theme_minimal(base_family = "PingFang", base_size = 13) +
  theme(plot.title = element_text(face = "bold", size = 16, hjust = 0.5, color = c26),
        plot.subtitle = element_text(size = 11, hjust = 0.5, color = "gray40"),
        axis.title.y.left = element_text(color = c26),
        axis.title.y.right = element_text(color = "#2E86C1"))

ggsave("R_09_2026月度分布.png", p9, width = 12, height = 6, dpi = 150)
cat("✅ 图9: 2026月度分布\n")

# ============================================================
# 图10: 两年累计金额增长曲线
# ============================================================
# 按月份排序的累计
d25_cum <- d25 %>% arrange(month_num) %>% 
  mutate(cum_amount = cumsum(amount_yi), month_id = month_num)
d26_cum <- d26 %>% arrange(month_num) %>% 
  mutate(cum_amount = cumsum(amount_yi), month_id = month_num)

# 按公告ID累计
d25_cum <- d25 %>% arrange(month_num) %>% mutate(idx = row_number(), cum = cumsum(amount_yi))
d26_cum <- d26 %>% arrange(month_num) %>% mutate(idx = row_number(), cum = cumsum(amount_yi))

p10 <- ggplot() +
  geom_line(data = d25_cum, aes(x = idx, y = cum, color = "2025年"), size = 1.5) +
  geom_point(data = d25_cum, aes(x = idx, y = cum, color = "2025年"), size = 2) +
  geom_line(data = d26_cum, aes(x = idx, y = cum, color = "2026年"), size = 1.5) +
  geom_point(data = d26_cum, aes(x = idx, y = cum, color = "2026年"), size = 2) +
  scale_color_manual(values = c("2025年" = c25, "2026年" = c26)) +
  labs(title = "补税金额累计增长曲线对比",
       subtitle = paste0("2026年85家公司累计78.6亿元 vs 2025年73家公司累计19.7亿元"),
       x = "公告序号（按时间排序）", y = "累计补税金额（亿元）",
       color = "") +
  theme_minimal(base_family = "PingFang", base_size = 13) +
  theme(plot.title = element_text(face = "bold", size = 17, hjust = 0.5),
        plot.subtitle = element_text(size = 11, hjust = 0.5, color = "gray40"),
        legend.position = c(0.15, 0.85),
        legend.background = element_rect(fill = "white", color = "gray80"))

ggsave("R_10_累计增长曲线.png", p10, width = 12, height = 7, dpi = 150)
cat("✅ 图10: 累计增长曲线\n")

cat("\n🎉 所有图表生成完毕！共10张PNG\n")
