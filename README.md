# members_panel.parquet

一列為一人參加一支遠征：94,999 列 × 171 欄，45,411 人。

## 前綴

| 前綴 | 意思 |
|---|---|
| 無底線 | Himalayan Database 原始欄位（members、exped） |
| `_` | 加工欄位，以下前綴都加在底線之後 |
| `_person_` | 個人編號、連結品質、出現次數與權重 |
| `_prior_` | 此人在更早季節的經歷 |
| `_cred_` | 法案證書（先前登頂 ≥ 7000 m 峰） |
| `_pk_` | 山峰屬性 |
| `_team_` | 整支隊伍的組成與配置（含自己） |
| `_tm_` | 同隊其他人的組成（不含自己）；`_tm_mem_` 只算非雇用隊友，`_tm_hired_` 只算雇用隊友 |
| `_mem_` | 隊員彙總（來自隊伍層級） |
| `_wx_` | ERA5 降水、雲量 |

## Schema

| 欄位 | 型別 | 說明 |
|---|---|---|
| `_person_id` | int32 | 個人編號：同一人跨遠征（名＋姓＋出生年＋國籍） |
| `_person_link_weak` | bool | 缺出生年，連結較不可靠 |
| `_EXPKEY` | string | 隊伍主鍵：EXPID＋年份（EXPID 跨世紀重複） |
| `EXPID` | string | 遠征 ID（連到 exped） |
| `MEMBID` | string | 隊內序號（與 EXPID 組成主鍵） |
| `YEAR` | Int16 | 年份 |
| `SEASON` | int64 | 季節：0=未知, 1=春, 2=夏, 3=秋, 4=冬 |
| `PEAKID` | string | 山峰代碼 |
| `_pk_pkname` | string | 山名 |
| `_pk_heightm` | int64 | 山高（m） |
| `HOST` | int64 | 攀登側：1=尼泊爾, 2=中國, 3=印度 |
| `_season_order` | int64 | 此人在 HD 的第幾個遠征季 |
| `HIRED` | bool | 雇用人員（雪巴、挑夫） |
| `SHERPA` | bool | 雪巴族 |
| `SEX` | string | 性別：M=男, F=女, X=不明 |
| `_age` | float64 | 攀登時年齡（CALCAGE>0） |
| `CITIZEN` | string | 國籍 |
| `STATUS` | string | 隊內角色（Climber、Leader、H-A Worker…） |
| `MSUCCESS` | bool | 個人是否登頂（主要結果變數之一） |
| `DEATH` | bool | 是否死亡（主要結果變數） |
| `_sev_event` | bool | 死亡、受傷或凍傷（複合結果） |
| `_cred_7000_np` | bool | 法案證書：先前在尼泊爾側登頂 ≥7000 m 峰 |
| `_cred_7000_any` | bool | 先前登頂 ≥7000 m 峰（不限側） |
| `MYEAR` | Int16 | 年份（字串） |
| `MSEASON` | int64 | 季節：0=未知, 1=春, 2=夏, 3=秋, 4=冬 |
| `YOB` | string | 出生年（字串） |
| `CALCAGE` | int64 | 推算的攀登時年齡（0＝未知，分析時當缺值） |
| `OCCUPATION` | string | 職業 |
| `LEADER` | bool | 領隊 |
| `DEPUTY` | bool | 副領隊 |
| `BCONLY` | bool | 只到基地營 |
| `NOTTOBC` | bool | 未到基地營 |
| `SUPPORT` | bool | 支援人員（非攀登） |
| `DISABLED` | bool | 身心障礙攀登者 |
| `TIBETAN` | bool | 藏族 |
| `MCLAIMED` | bool | 宣稱登頂 |
| `MDISPUTED` | bool | 登頂有爭議 |
| `MSOLO` | bool | 單攻 |
| `MTRAVERSE` | bool | 縱走 |
| `MSKI` | bool | 滑雪下山 |
| `MPARAPENTE` | bool | 飛行傘下山 |
| `MSPEED` | string | 速攻（可能空值） |
| `MHIGHPT` | bool | 到達遠征最高點 |
| `MPERHIGHPT` | int64 | 個人最高到達高度（m；0＝未知） |
| `MSMTDATE1` | datetime | 第 1 次登頂日期 |
| `MSMTDATE2` | datetime | 第 2 次登頂日期（同遠征再登） |
| `MSMTDATE3` | datetime | 第 3 次登頂日期 |
| `MSMTTIME1` | string | 第 1 次登頂時間 HHMM |
| `MSMTTIME2` | string | 第 2 次登頂時間 |
| `MSMTTIME3` | string | 第 3 次登頂時間 |
| `MROUTE1` | int64 | 第 1 次登頂走的路線（對應 exped 的 ROUTE1–4；0＝無） |
| `MROUTE2` | int64 | 第 2 次登頂路線 |
| `MROUTE3` | int64 | 第 3 次登頂路線 |
| `MASCENT1` | int64 | 第 1 次登頂的序次（該峰第幾次登頂；0＝無） |
| `MASCENT2` | int64 | 第 2 次登頂序次 |
| `MASCENT3` | int64 | 第 3 次登頂序次 |
| `MO2USED` | bool | 個人有用氧 |
| `MO2NONE` | bool | 個人完全未用氧 |
| `MO2CLIMB` | bool | 攀登時用氧 |
| `MO2DESCENT` | bool | 下撤時用氧 |
| `MO2SLEEP` | bool | 睡眠時用氧 |
| `MO2MEDICAL` | bool | 醫療用氧 |
| `MO2NOTE` | string | 用氧說明（如 C4 to smt to C4） |
| `DEATHDATE` | datetime | 死亡日期 |
| `DEATHTIME` | string | 死亡時間 HHMM |
| `DEATHTYPE` | int64 | 死因代碼：0=未指明, 1=高山病, 2=衰竭, 3=失溫或凍傷, 4=墜落, 5=冰河裂隙, 6=冰瀑崩塌, 7=雪崩, 8=落石或落冰, 9=失蹤, 10=疾病（非高山病）, 11=其他, 12=不明 |
| `DEATHHGTM` | int64 | 死亡高度（m；0＝未知） |
| `DEATHCLASS` | int64 | 死亡情境分類代碼（0–7，0＝無）；確切對照請查 HD 使用手冊 |
| `AMS` | bool | 與高山病有關 |
| `WEATHER` | bool | 與天氣有關（死亡或受傷） |
| `INJURY` | bool | 是否受傷 |
| `INJURYDATE` | datetime | 受傷日期 |
| `INJURYTIME` | string | 受傷時間 |
| `INJURYTYPE` | int64 | 傷害代碼：0=未指明, 1=高山病, 2=衰竭, 3=凍傷, 4=雪盲, 5=墜落, 6=冰河裂隙, 7=冰瀑崩塌, 8=雪崩, 9=落石或落冰, 10=疾病（非高山病）, 11=其他, 12=不明 |
| `INJURYHGTM` | int64 | 受傷高度（m） |
| `DEATHNOTE` | string | 死亡或受傷說明（如 Pulmonary edema、Frostbitten toes） |
| `MEMBERMEMO` | string | 隊員備註（如第幾座 8000 m 峰） |
| `MSMTBID` | int64 | 登頂衝刺狀態：0=未指明, 1=沒有衝頂, 2=在高營之下放棄, 3=在高營放棄, 4=高營之上放棄, 5=衝頂成功（請以手冊核對） |
| `MSMTTERM` | int64 | 衝頂中止原因代碼（0–20，類似 TERMREASON 的細分；請查手冊） |
| `HCN` | int64 | Himalayan Club 雪巴登記號（0＝無） |
| `MSMTNOTE1` | float64 | 第 1 次登頂備註代碼（新版欄位，約 24% 有值） |
| `MSMTNOTE2` | float64 | 第 2 次登頂備註代碼 |
| `MSMTNOTE3` | float64 | 第 3 次登頂備註代碼 |
| `DEATHRTE` | float64 | 死亡是否在登山路線上的代碼（0/1/2，新版欄位） |
| `SMTDATE` | datetime | 登頂日期（未登頂者為空） |
| `BCDATE` | datetime | 抵達基地營日期 |
| `TERMDATE` | datetime | 遠征結束日期 |
| `TERMREASON` | int64 | 結束原因代碼：0=未知, 1=成功（主峰）, 2=成功（副峰或前峰）, 3=成功（宣稱）, 4=天候不佳, 5=路況不佳（深雪、雪崩、落石冰）, 6=意外（死亡或重傷）, 7=疾病、高山病、衰竭或凍傷, 8=補給、支援或裝備不足, 9=時間不足, 10=路線太難或經驗、體能、動機不足, 11=未抵達基地營, 12=未嘗試攀登, 13=傳聞中的嘗試, 14=其他 |
| `_pk_era5_lat` | float64 | ERA5 網格緯度 |
| `_pk_era5_lon` | float64 | ERA5 網格經度 |
| `_frostbite` | bool | 凍傷 |
| `_bid_abort_high` | bool | 在高營之上放棄衝頂 |
| `_prior_highpt` | float64 | 先前到過的最高高度（m） |
| `_prior_exps` | int64 | 先前遠征數 |
| `_prior_summit` | int64 | 先前登頂數 |
| `_prior_7k_attempt` | int64 | 先前 ≥7000 m 峰遠征數 |
| `_prior_7k_attempt_np` | int64 | 先前尼泊爾側 ≥7000 m 峰遠征數 |
| `_prior_7k_summit` | int64 | 先前 ≥7000 m 登頂數 |
| `_prior_7k_summit_np` | int64 | 先前尼泊爾側 ≥7000 m 登頂數 |
| `_prior_7k8k_summit_np` | int64 | 先前尼泊爾側 7000–7999 m 登頂數 |
| `_prior_8k_attempt` | int64 | 先前 8000 m 峰遠征數 |
| `_prior_8k_summit` | int64 | 先前 8000 m 登頂數 |
| `_prior_ever_summit` | int64 | 先前 Everest 登頂數 |
| `_prior_sev` | int64 | 先前重大事件數 |
| `_prior_nearmiss` | int64 | 先前 near-miss 數（高營之上放棄、凍傷、受傷） |
| `_years_since_last` | float64 | 距上次遠征年數 |
| `_first_in_hd` | bool | 第一次出現在 HD |
| `TOTMEMBERS` | int64 | 隊員（非雇用）人數 |
| `TOTHIRED` | int64 | 雇用人員（雪巴、高海拔挑夫）人數 |
| `_team_size_total` | int64 | 總人數（隊員＋雇用） |
| `_team_hired_ratio` | float64 | 雇用人員／隊員比 |
| `_mem_n_citizen` | float64 | 隊員國籍數（國籍多元性） |
| `_mem_o2_share` | float64 | 用氧比例 |
| `_team_share_prior_7000_summit` | float64 | 隊員中曾登 7000 m 以上峰的比例 |
| `_team_share_first_timer` | float64 | 隊員中新手比例 |
| `COMRTE` | string | 商業路線（可能空值） |
| `STDRTE` | string | 標準路線（可能空值） |
| `AGENCY` | string | 尼泊爾登山代辦公司 |
| `NATION` | string | 遠征隊主要國籍 |
| `_pk_region` | int64 | 大區代碼（1–7） |
| `_pk_himal` | int64 | 山群代碼 |
| `_pk_7000plus` | bool | 山高 ≥ 7000 m |
| `_pk_8000plus` | bool | 山高 ≥ 8000 m |
| `_wx_anchor_date` | datetime | 天氣錨定日：登頂日，沒登頂則用結束日（UTC 日） |
| `_wx_anchor_is_summit` | bool | 錨定日是否為登頂日 |
| `_wx_anchor_tp_mm` | float32 | 錨定日降水量（mm／日） |
| `_wx_anchor_tcc_mean` | float32 | 錨定日平均雲量（0–1） |
| `_wx_win_tp_mm` | float32 | 遠征期間總降水（mm） |
| `_wx_win_wet_days` | float64 | 遠征期間日降水 ≥ 5 mm 的天數 |
| `_wx_win_tcc_mean` | float32 | 遠征期間平均雲量 |
| `_wx_bc_tp_mm` | float32 | 抵達基地營後第 5–25 天降水（mm，山峰網格） |
| `_wx_bc_wetdays` | float64 | 同期間日降水 ≥5 mm 天數 |
| `_wx_bc_days` | float64 | 同期間有資料天數 |
| `_wx_season_tp_mm` | float32 | 該年標準登頂窗口降水（春 4/25–5/25、秋 9/25–10/25，mm） |
| `_tm_n_listed` | float64 | 同隊其他登錄者人數（不含自己） |
| `_tm_n_members` | float64 | 同隊其他非雇用隊員人數 |
| `_tm_n_hired_listed` | float64 | 同隊其他有登錄的雇用人員人數 |
| `_tm_n_leaders` | float64 | 同隊其他非雇用者中的領隊數 |
| `_tm_share_hired_listed` | float64 | 隊友中雇用人員比例 |
| `_tm_share_sherpa` | float64 | 隊友中 Sherpa 比例 |
| `_tm_share_same_citizen` | float64 | 與自己同國籍的隊友比例 |
| `_tm_mem_share_female` | float64 | 非雇用隊友中女性比例 |
| `_tm_mem_share_cred_7000_np` | float64 | 非雇用隊友中持法案證書比例 |
| `_tm_mem_share_nocred` | float64 | 非雇用隊友中未持證比例 |
| `_tm_mem_share_first_timer` | float64 | 非雇用隊友中首次出現在 HD 的比例 |
| `_tm_mem_share_8k_summiter` | float64 | 非雇用隊友中登頂過 8000 m 的比例 |
| `_tm_mem_mean_prior_exps` | float64 | 非雇用隊友平均先前遠征數 |
| `_tm_mem_mean_age` | float64 | 非雇用隊友平均年齡 |
| `_tm_hired_mean_prior_summit` | float64 | 有登錄的雇用隊友平均先前登頂數 |
| `_tm_hired_mean_prior_ever_summit` | float64 | 有登錄的雇用隊友平均先前 Everest 登頂數 |
| `_tm_hired_share_8k_summiter` | float64 | 有登錄的雇用隊友中登頂過 8000 m 的比例 |
| `_team_hired_per_member` | float64 | TOTHIRED ÷ TOTMEMBERS（雇用人員比） |
| `_team_hired_per_nocred_member` | float64 | TOTHIRED ÷ 未持證非雇用隊員數（含自己） |
| `_team_hired_per_first_timer` | float64 | TOTHIRED ÷ 新手非雇用隊員數（含自己） |
| `_team_member_listed_coverage` | float64 | 登錄的非雇用隊員 ÷ TOTMEMBERS |
| `_team_hired_listed_coverage` | float64 | 登錄的雇用人員 ÷ TOTHIRED（HD 雇用人員只部分登錄） |
| `_role` | string | 角色：client／leader_guide／hired／support |
| `_prior_led` | int64 | 此人先前擔任領隊的季數 |
| `_team_leader_pid` | float64 | 該隊領隊的 _person_id（非雇用 LEADER 中經驗最多者） |
| `_team_leader_prior_exps` | float64 | 領隊先前遠征數 |
| `_team_leader_prior_8k_summit` | float64 | 領隊先前 8000 m 登頂數 |
| `_team_leader_prior_ever_summit` | float64 | 領隊先前 Everest 登頂數 |
| `_team_leader_prior_led` | float64 | 領隊先前帶隊次數 |
| `_team_leader_is_self` | bool | 自己就是該隊領隊 |
| `_team_n_leader_rows` | int64 | 該隊非雇用 LEADER 人數 |
| `_team_sirdar_prior_summit` | float64 | sirdar（雇用人員總領隊）先前登頂數 |
| `_team_sirdar_prior_ever_summit` | float64 | sirdar 先前 Everest 登頂數 |
| `_person_n_rows` | int64 | 此人在 HD 出現的總列數 |
| `_person_weight` | float64 | 1 ÷ person_n_rows，讓每人權重相同 |
| `_person_n_exp_same_season` | int64 | 此人同一季參加的遠征數 |
| `_dup_same_peak_season` | bool | 同一季同一座山出現兩次以上 |
