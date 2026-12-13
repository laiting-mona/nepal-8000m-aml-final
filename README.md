# exped.parquet

團隊層級（一列＝一支遠征）：11,854 列 × 175 欄。

## 前綴

| 前綴 | 意思 |
|---|---|
| `（大寫，無前綴）` | Himalayan Database 原始遠征欄位 |
| `EXPKEY` | 團隊主鍵＝EXPID＋年份 |
| `pk_` | 山峰屬性（peaks） |
| `mem_` | 隊員彙總，不含雇用人員（members） |
| `exp_` | 隊員過去經驗，跨遠征連結同一人 |
| `hir_` | 雇用人員彙總（雪巴、挑夫） |
| `dth_` | 死亡：死因、階段、高度 |
| `ref_` | 文獻筆數（refer） |
| `team_` | 團隊結果（衍生） |
| `wx_` | ERA5 天氣：降水、雲量 |

## Schema

| 欄位 | 型別 | 說明 |
|---|---|---|
| EXPID | string | 遠征 ID（主鍵）：峰代碼＋年份末兩碼＋季節＋序號，如 EVER21101 |
| PEAKID | string | 山峰代碼（連到 peaks） |
| YEAR | Int16 | 年份（字串，分析前轉 int） |
| SEASON | int64 | 季節：0=未知, 1=春, 2=夏, 3=秋, 4=冬 |
| HOST | int64 | 主辦國（從哪一側攀登）：0=未知, 1=尼泊爾, 2=中國, 3=印度 |
| ROUTE1 | string | 路線 1 名稱 |
| ROUTE2 | string | 路線 2 名稱（同隊多路線時） |
| ROUTE3 | string | 路線 3 名稱 |
| ROUTE4 | string | 路線 4 名稱 |
| NATION | string | 遠征隊主要國籍 |
| LEADERS | string | 領隊姓名 |
| SPONSOR | string | 贊助者或遠征隊名稱 |
| SUCCESS1 | bool | 路線 1 是否有人登頂 |
| SUCCESS2 | bool | 路線 2 是否成功 |
| SUCCESS3 | bool | 路線 3 是否成功 |
| SUCCESS4 | bool | 路線 4 是否成功 |
| ASCENT1 | string | 路線 1 的登頂序次（如 1st＝該峰該路線首登） |
| ASCENT2 | string | 路線 2 登頂序次 |
| ASCENT3 | string | 路線 3 登頂序次 |
| ASCENT4 | string | 路線 4 登頂序次 |
| CLAIMED | bool | 登頂為宣稱（未證實） |
| DISPUTED | bool | 登頂有爭議 |
| COUNTRIES | string | 隊員國籍清單 |
| APPROACH | string | 入山路線（文字） |
| BCDATE | datetime | 抵達基地營日期 |
| SMTDATE | datetime | 登頂日期（未登頂者為空） |
| SMTTIME | string | 登頂時間 HHMM（文字） |
| SMTDAYS | int64 | 基地營到登頂的天數（0＝不適用或未知） |
| TOTDAYS | int64 | 在山上總天數（0＝未知） |
| TERMDATE | datetime | 遠征結束日期 |
| TERMREASON | int64 | 結束原因代碼：0=未知, 1=成功（主峰）, 2=成功（副峰或前峰）, 3=成功（宣稱）, 4=天候不佳, 5=路況不佳（深雪、雪崩、落石冰）, 6=意外（死亡或重傷）, 7=疾病、高山病、衰竭或凍傷, 8=補給、支援或裝備不足, 9=時間不足, 10=路線太難或經驗、體能、動機不足, 11=未抵達基地營, 12=未嘗試攀登, 13=傳聞中的嘗試, 14=其他 |
| TERMNOTE | string | 結束原因補充（文字，常含放棄高度） |
| HIGHPOINT | int64 | 遠征最高到達高度（m；0＝未知） |
| TRAVERSE | bool | 縱走 |
| SKI | bool | 滑雪下山 |
| PARAPENTE | bool | 飛行傘下山 |
| CAMPS | int64 | 基地營以上營地數 |
| ROPE | int64 | 固定繩長度（m） |
| TOTMEMBERS | int64 | 隊員（非雇用）人數 |
| SMTMEMBERS | int64 | 登頂隊員人數 |
| MDEATHS | int64 | 隊員死亡人數 |
| TOTHIRED | int64 | 雇用人員（雪巴、高海拔挑夫）人數 |
| SMTHIRED | int64 | 登頂雇用人員人數 |
| HDEATHS | int64 | 雇用人員死亡人數 |
| NOHIRED | bool | 基地營以上未使用雇用人員 |
| O2USED | bool | 有使用氧氣 |
| O2NONE | bool | 完全未用氧 |
| O2CLIMB | bool | 攀登時用氧 |
| O2DESCENT | bool | 下撤時用氧 |
| O2SLEEP | bool | 睡眠時用氧 |
| O2MEDICAL | bool | 醫療用氧 |
| O2TAKEN | bool | 有攜帶氧氣（不一定使用） |
| O2UNKWN | bool | 用氧情形不明 |
| OTHERSMTS | string | 同行程攀登的其他山（文字） |
| CAMPSITES | string | 營地與日期紀錄（文字） |
| ROUTEMEMO | string | 路線與經過紀錄（長文字） |
| ACCIDENTS | string | 意外紀錄（文字） |
| ACHIEVMENT | string | 成就（如國家首登） |
| AGENCY | string | 尼泊爾登山代辦公司 |
| COMRTE | string | 商業路線（可能空值） |
| STDRTE | string | 標準路線（可能空值） |
| PRIMRTE | bool | 路線資訊記在主紀錄（與 PRIMID 合併） |
| PRIMMEM | bool | 隊員資訊記在主紀錄 |
| PRIMREF | string | 參考文獻記在主紀錄 |
| PRIMID | string | 主紀錄的 EXPID（多隊共用許可或合併時） |
| CHKSUM | int64 | 資料庫內部校驗碼，分析不用 |
| EXPKEY | string | 團隊主鍵＝EXPID＋年份（EXPID 有 5 個跨世紀重複，例如 EVER21101 同時是 1921 與 2021） |
| pk_pkname | string | 山名 |
| pk_heightm | int64 | 山高（m） |
| pk_himal | int64 | 山群代碼 |
| pk_region | int64 | 大區代碼（1–7） |
| pk_open | bool | 是否開放 |
| pk_trekking | bool | 是否健行峰 |
| pk_phost | int64 | 山峰所在國代碼 |
| pk_pstatus | int64 | 1=未登, 2=已登 |
| pk_pyear | Int16 | 首登年份 |
| pk_lat | float64 | 山峰緯度（僅 6500 m 以上） |
| pk_lon | float64 | 山峰經度 |
| pk_coord_source | string | 座標來源 |
| pk_era5_lat | float64 | ERA5 網格緯度 |
| pk_era5_lon | float64 | ERA5 網格經度 |
| pk_era5_level_hpa | Int16 | 使用的氣壓層（350 或 400 hPa） |
| pk_7000plus | bool | 山高 ≥ 7000 m |
| pk_8000plus | bool | 山高 ≥ 8000 m |
| mem_n | float64 | 隊員人數（members 表、非雇用；與 TOTMEMBERS 約 1% 不一致） |
| mem_female_n | float64 | 女性隊員數 |
| mem_age_mean | float64 | 隊員平均年齡（CALCAGE>0） |
| mem_age_min | float64 | 最小年齡 |
| mem_age_max | float64 | 最大年齡 |
| mem_age_sd | float64 | 年齡標準差 |
| mem_age_missing_n | float64 | 年齡缺值人數 |
| mem_n_citizen | float64 | 隊員國籍數（國籍多元性） |
| mem_success_n | float64 | 登頂隊員數 |
| mem_death_n | float64 | 隊員死亡數 |
| mem_injury_n | float64 | 隊員受傷數 |
| mem_frostbite_n | float64 | 隊員凍傷數 |
| mem_ams_n | float64 | 高山病相關事件數 |
| mem_weather_event_n | float64 | 與天氣有關的事件數 |
| mem_o2_n | float64 | 用氧隊員數 |
| mem_o2_climb_n | float64 | 攀登時用氧人數 |
| mem_o2_none_n | float64 | 完全不用氧人數 |
| mem_bid_n | float64 | 有衝頂（含中途放棄）的隊員數 |
| mem_bid_abort_high_n | float64 | 在高營之上放棄衝頂的人數（near-miss 指標） |
| mem_highpt_max | float64 | 隊員個人最高點的最大值（m） |
| mem_bconly_n | float64 | 只到基地營的隊員數 |
| exp_prior_exps_mean | float64 | 隊員過去遠征次數平均（只計更早的年份與季節） |
| exp_prior_exps_max | float64 | 隊員過去遠征次數最大值 |
| exp_prior_summits_mean | float64 | 隊員過去登頂次數平均 |
| exp_share_prior_7000_summit | float64 | 曾登頂 7000 m 以上峰的隊員比例（對應 7000 m 規則） |
| exp_share_prior_8000_summit | float64 | 曾登頂 8000 m 峰的隊員比例 |
| exp_share_prior_7000_attempt | float64 | 曾參加 7000 m 以上峰遠征的隊員比例 |
| exp_share_first_timer | float64 | 在 HD 中第一次出現（無經驗）的隊員比例 |
| exp_share_prior_nearmiss | float64 | 過去經歷過 near-miss（隊友死亡、在高營之上放棄、凍傷）的隊員比例 |
| exp_prior_highpt_max | float64 | 隊員過去到過的最高高度（m） |
| exp_share_weak_link | float64 | 缺出生年、身分連結較不可靠的隊員比例 |
| mem_female_share | float64 | 女性比例 |
| mem_o2_share | float64 | 用氧比例 |
| mem_success_share | float64 | 隊員登頂比例 |
| mem_leader_age | float64 | 領隊年齡 |
| mem_leader_female | string | 領隊為女性 |
| mem_leader_citizen | string | 領隊國籍 |
| exp_leader_prior_exps | float64 | 領隊過去遠征次數 |
| exp_leader_prior_8000_summits | float64 | 領隊過去 8000 m 登頂次數 |
| mem_nepal_share | float64 | 尼泊爾籍隊員比例 |
| hir_n | float64 | 雇用人員數（members 表） |
| hir_sherpa_n | float64 | 雪巴人數 |
| hir_success_n | float64 | 登頂雇用人員數 |
| hir_death_n | float64 | 雇用人員死亡數 |
| hir_injury_n | float64 | 雇用人員受傷數 |
| hir_o2_n | float64 | 用氧雇用人員數 |
| hir_age_mean | float64 | 雇用人員平均年齡 |
| hir_prior_summits_mean | float64 | 雇用人員過去登頂次數平均（雪巴同名多，連結有雜訊） |
| hir_prior_8000_summits_mean | float64 | 雇用人員過去 8000 m 登頂次數平均（同上） |
| dth_type_ams | float64 | 死因為「高山病」的人數 |
| dth_type_avalanche | float64 | 死因為「雪崩」的人數 |
| dth_type_crevasse | float64 | 死因為「冰河裂隙」的人數 |
| dth_type_disappearance | float64 | 死因為「失蹤」的人數 |
| dth_type_exhaustion | float64 | 死因為「衰竭」的人數 |
| dth_type_exposure_frostbite | float64 | 死因為「失溫或凍傷」的人數 |
| dth_type_fall | float64 | 死因為「墜落」的人數 |
| dth_type_icefall | float64 | 死因為「冰瀑崩塌」的人數 |
| dth_type_illness | float64 | 死因為「疾病（非高山病）」的人數 |
| dth_type_other | float64 | 死因為「其他」的人數 |
| dth_type_rock_ice_fall | float64 | 死因為「落石或落冰」的人數 |
| dth_type_unknown | float64 | 死因為「不明」的人數 |
| dth_stage_after_bc | float64 | 死亡階段為「離開基地營後」的人數（DEATHCLASS 對照由死亡紀錄推定） |
| dth_stage_ascent_route | float64 | 死亡階段為「上攀或修路階段（非衝頂）」的人數（DEATHCLASS 對照由死亡紀錄推定） |
| dth_stage_at_bc | float64 | 死亡階段為「在基地營」的人數（DEATHCLASS 對照由死亡紀錄推定） |
| dth_stage_other_descent | float64 | 死亡階段為「其他下撤（未登頂撤退）」的人數（DEATHCLASS 對照由死亡紀錄推定） |
| dth_stage_summit_bid | float64 | 死亡階段為「衝頂途中」的人數（DEATHCLASS 對照由死亡紀錄推定） |
| dth_stage_summit_descent | float64 | 死亡階段為「登頂後下撤」的人數（DEATHCLASS 對照由死亡紀錄推定） |
| dth_stage_to_bc | float64 | 死亡階段為「前往基地營途中」的人數（DEATHCLASS 對照由死亡紀錄推定） |
| dth_n | float64 | 死亡總數（隊員＋雇用） |
| dth_hgt_max | float64 | 最高死亡高度（m） |
| dth_above_8000_n | float64 | 8000 m 以上死亡數 |
| dth_above_7000_n | float64 | 7000 m 以上死亡數 |
| dth_first_date | datetime | 第一位死者的死亡日期 |
| dth_weather_related_n | float64 | 與天氣有關的死亡數 |
| dth_ams_related_n | float64 | 與高山病有關的死亡數 |
| ref_n | float64 | 文獻筆數（5 個重複 EXPID 留空） |
| team_success | bool | 團隊至少一人登頂（任一路線） |
| team_deaths | int64 | 團隊死亡數 MDEATHS+HDEATHS |
| team_any_death | bool | 團隊是否有人死亡（主要結果變數） |
| team_member_death | bool | 是否有隊員（非雇用）死亡 |
| team_summit_rate | float64 | 隊員登頂率 SMTMEMBERS/TOTMEMBERS |
| team_size_total | int64 | 總人數（隊員＋雇用） |
| team_hired_ratio | float64 | 雇用人員／隊員比 |
| team_nearmiss | bool | 團隊有 near-miss（高營之上放棄、凍傷或受傷） |
| wx_anchor_date | datetime | 天氣錨定日：登頂日，沒登頂則用結束日（UTC 日） |
| wx_anchor_is_summit | bool | 錨定日是否為登頂日 |
| wx_anchor_tp_mm | float32 | 錨定日降水量（mm／日） |
| wx_anchor_tcc_mean | float32 | 錨定日平均雲量（0–1） |
| wx_win_tp_mm | float32 | 遠征期間總降水（mm） |
| wx_win_wet_days | float64 | 遠征期間日降水 ≥ 5 mm 的天數 |
| wx_win_tcc_mean | float32 | 遠征期間平均雲量 |
