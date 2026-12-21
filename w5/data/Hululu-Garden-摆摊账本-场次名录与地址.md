---
title: Hululu Garden 摆摊账本 · 场次名录与地址
tags: [摆摊账本, 场次名录, 集市地址]
updated_at: 2026-12-08
source: workbuddy
---

# Hululu Garden 摆摊账本 · 场次名录与地址

录入时 G/H 列必须一字不差复用这里的写法。差一个字，透视表就会把同一场拆成两行。

## 主表（集市类型 | 地点）

| 集市类型（G 列） | 地点（H 列） |
|---|---|
| De Anza Flea Market | 21250 Stevens Creek Blvd, Cupertino, CA 95014, USA |
| WALNUT CREEK MAKERS MARKET | BROADWAY PLAZA @ WALNUT CREEK |
| SANTANA ROW MAKERS MARKET | SANTANA ROW @ SAN JOSE |
| LOS GATOS MAKERS MARKET | LOS GATOS MAKERS MARKET |
| Ohlone College Flea Market | 43600 Mission Blvd, Fremont, CA 94539, USA |
| 42nd annual Telegraph Avenue Holiday street Fair | Telegraph Avenue. |
| Head West Walnut Creek | N. MAIN STREET |
| Head West San Mateo | South B Street, San Mateo |
| Head West Los Altos | State Street, Los Altos |
| Head West Ferry Building | Ferry Building, San Francisco |
| Melrose Trading Post | 544 N Fairfax Avenue, LA, CA 90036 |
| SJ Made Fest | History Park, San Jose |
| Berryessa | Berryessa |
| The Mountain View Art and Wine Festival | Castro Street in downtown Mountain View |
| 2026 Millbrae Mid-Autumn Festival | 200 Broadway - 490 Broadway, Millbrae, CA 94030 |
| Berkeley flea market | 1937 Ashby Ave（原表写作 `Berkeley flea marke`，缺 t） |
| Downtown Main Street Village, Cupertino | California Artists（⚠️ 这场 G/H 颠倒，G 写地址、H 写主办方） |
| O.M.G Entertainment | 330 S Murphy Ave, Sunnyvale, CA 94086（Cityline Sunnyvale） |

> David 口语里说的「Cupertino main street」就是 `Downtown Main Street Village, Cupertino`，录入时复用历史写法，不要写新名字。

## 场次缩写对照（用于成单代码）

| 缩写 | 场次 |
|---|---|
| DAFM | De Anza Flea Market |
| SJMF | SJ Made Fest |
| SRMM | Santana Row Makers Market |
| WCMM | Walnut Creek Makers Market |
| LGMM | Los Gatos Makers Market |
| OCFM | Ohlone College Flea Market |
| HWWC / HWSM / HWLA / HWFB | Head West 各场（Walnut Creek / San Mateo / Los Altos / Ferry Building） |
| MTVF | The Mountain View Art and Wine Festival |
| MBMAF | Millbrae Mid-Autumn Festival |
| MTP | Melrose Trading Post |
| BRC | Berryessa |
| OMGE | O.M.G Entertainment |
| CMS | Cupertino Main Street（Downtown Main Street Village, Cupertino） |

## 三个注意事项

1. **`O.M.G Entertainment` 是主办方名，不是场地名。** 若以后它在别的城市办活动，两场会在透视表合并，届时应改成 `O.M.G Entertainment - Sunnyvale` 这类带场地的写法。
2. **连续两天同一活动不留分隔空行**，目前有三处：07/18→07/19（Cupertino，California Artists）、09/12→09/13（Mountain View）、10/31→11/01（O.M.G Entertainment）。12/05 是单天场，与上一场之间要有橙色分隔行。
3. **两天摊位费的记法**：10/31–11/01 那次把两天合计 -150 全部记在 10/31 名下（说明写「两天一共 300，取四分之一」），11/01 不再单独记。若以后沿用这种写法，首日净额会被压低，看场次汇总时要注意。
4. 历史遗留：`Berkeley flea marke` 缺 t、`2026 Milbrae…` 被截断，未改。
