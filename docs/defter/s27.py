# S27 · ANOVA ve çoklu karşılaştırmalar
# Kesit İstatistik ders defteri (Python betiği). kesit/ klasörü bu dosyanın yanında olmalı.
import math
import numpy as np, pandas as pd
from scipy import stats
import statsmodels.formula.api as smf
V = "kesit/"   # veri paketinin (kesit-veri.zip) açıldığı klasör
orders = pd.read_csv(V + "orders.csv", parse_dates=["order_date"])
items = pd.read_csv(V + "order_items.csv"); items["tutar"] = items.quantity * items.unit_price * (1 - items.discount)
products = pd.read_csv(V + "products.csv")
customers = pd.read_csv(V + "customers.csv")
ab = pd.read_csv(V + "ab_test.csv")
web = pd.read_csv(V + "web_events.csv", parse_dates=["event_time"])
flights = pd.read_csv(V + "hv_flights.csv", parse_dates=["sched_dep", "sched_arr", "actual_dep", "actual_arr"])
flights["gecikme"] = (flights.actual_dep - flights.sched_dep).dt.total_seconds() / 60   # kalkış gecikmesi, dakika
delays = pd.read_csv(V + "hv_delays.csv")
bookings = pd.read_csv(V + "hv_bookings.csv")
lk = pd.read_csv(V + "lk_orders.csv", parse_dates=["placed_at", "picked_at", "delivered_at"])
lk["sure"] = (lk.delivered_at - lk.placed_at).dt.total_seconds() / 60   # teslim süresi, dakika
ratings = pd.read_csv(V + "lk_ratings.csv")
couriers = pd.read_csv(V + "lk_couriers.csv")
emp = pd.read_csv(V + "ik_employees.csv", parse_dates=["hire_date", "term_date"])
survey = pd.read_csv(V + "ik_survey.csv")
txns = pd.read_csv(V + "bank_txns.csv", parse_dates=["txn_time"])
bcust = pd.read_csv(V + "bank_customers.csv")
gunluk = pd.read_csv(V + "bk_gunluk.csv", parse_dates=["tarih"])
teslim = lk[lk.status == "teslim"]            # teslim edilen siparişler
inen = flights[flights.status == "landed"]     # inen uçuşlar

# %% Görev 1: Tek yönlü ANOVA: üç ödeme yöntemine göre teslim süresi; F istatistiği (3 basamak)
cevap = stats.f_oneway(*[g.sure for _, g in teslim.groupby("payment")]).statistic
assert abs(cevap - 0.171929) <= 0.000859645, cevap
print("Görev 1:", round(cevap, 3), "✓")

# %% Görev 2: Aynı ANOVA'nın p değeri (4 basamak)
cevap = stats.f_oneway(*[g.sure for _, g in teslim.groupby("payment")]).pvalue
assert abs(cevap - 0.842043) <= 0.004210215, cevap
print("Görev 2:", round(cevap, 4), "✓")

# %% Görev 3: Rötar nedenlerine göre rötar dakikası ANOVA F istatistiği (3 basamak)
cevap = stats.f_oneway(*[g.minutes for _, g in delays.groupby("reason")]).statistic
assert abs(cevap - 4.228617) <= 0.021143085, cevap
print("Görev 3:", round(cevap, 3), "✓")

# %% Görev 4: Aynı rötar verisinde yayılımlar eşit mi? Levene testinin p değeri (4 basamak; scipy varsayılanı, medyan merkezli). Küçükse Tukey yerine Games–Howell düşün.
cevap = stats.levene(*[g.minutes for _, g in delays.groupby("reason")]).pvalue
assert abs(cevap - 0.014885) <= 7.4425e-05, cevap
print("Görev 4:", round(cevap, 4), "✓")

# %% Görev 5: Games–Howell (statsmodels 0.15+): hava ile hava_trafik çiftinin düzeltilmiş p değeri (4 basamak). Aynı çift Tukey HSD'de 0,0376 çıkıyor; fark neden?
from statsmodels.stats.multicomp import pairwise_tukeyhsd
r = pairwise_tukeyhsd(delays.minutes, delays.reason, use_var="unequal")
t = pd.DataFrame(r.summary().data[1:], columns=r.summary().data[0])
cevap = t[(t.group1 == "hava") & (t.group2 == "hava_trafik")]["p-adj"].iloc[0]
assert abs(cevap - 0.0608) <= 0.000304, cevap
print("Görev 5:", round(cevap, 4), "✓")

# %% Görev 6: Games–Howell: teknik − hava farkının %95 eşzamanlı aralığının üst sınırı (dakika, 2 basamak). Sıfırın altındaysa teknik nedenli rötarlar hava nedenlilerden kısadır.
from statsmodels.stats.multicomp import pairwise_tukeyhsd
r = pairwise_tukeyhsd(delays.minutes, delays.reason, use_var="unequal")
t = pd.DataFrame(r.summary().data[1:], columns=r.summary().data[0])
cevap = t[(t.group1 == "hava") & (t.group2 == "teknik")]["upper"].iloc[0]
assert abs(cevap - -3.3061) <= 0.02, cevap
print("Görev 6:", round(cevap, 2), "✓")
