# Grove42 Slide　調好再鎖的分體底座

[開始試擺](https://bally65.github.io/cedar-keyboards/slide.html)　·　[底座製作包](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Slide-kit.zip)　·　[配套的 Snap 凹面熱插拔鍵盤](https://bally65.github.io/cedar-keyboards/downloads/Grove42-Snap-kit.zip)

給需要調整左右手距離、外轉角、掌托落點的人。先在網頁試擺，再照調整卡鎖定。每手設定可以不同。這是未製作實物的機械設計。數字描述設計行程，無法由單一掌寬預測每個人的舒適姿勢。

## 手放上去怎麼調

先坐到平常打字的位置，前臂放鬆。從「平放起點」開始，讓左右食指自然落在 F 和 J。每次只調一項，先短時間試打。用力壓住掌托、手腕需要扭轉、拇指搆不到，都是需要重新調整的訊號。調完試按鍵盤四角，確認不會滑動、翹起或把線拉緊。感覺不適就停止。

| 項目 | 可調範圍 | 鎖定方式 |
| --- | --- | --- |
| 左右手寬度 | 每側軸心距底板中線 94–188 mm，依角度自動縮限。兩軸總距 188–376 mm | 兩顆 M5 一起鬆開，沿直槽移動 |
| 外轉角 | 每側 −4° 到 +20°，網頁以 1° 為一步 | 內側圓孔作轉軸，外側螺絲走弧槽。交替鎖緊 |
| 內側抬高 | 0°、5°、10°、15°、20° | 取下鍵盤，拆兩支 M5，換該側的指定角度托架 |
| 掌托前後 | 從最近鍵盤的一端向自己移 0–22 mm | 鬆開底面兩支 M3，沿長槽同步滑動再鎖緊 |
| 掌托橫移 | 往外 6 mm、置中、往內 6 mm | 取下兩支 M3，在掌托兩個支腳上各改選同位置的孔 |
| 單手按鍵間距及彎曲 | 標準指列投影節距 19.05 mm，製作後固定 | 要改指列曲率請在製板前使用 [手型工坊](https://bally65.github.io/cedar-keyboards/arc.html) 和 Snap 製圖程式 |

**兩軸總距、兩側淨空和 F 到 J 的距離是不同的數字。** 先用 F 與 J 的水平距離找舒服的位置，再用左右轉軸座標裝配。淨距來自結構、掌托全行程、標準鍵帽和插頭外框往中間的最大投影。每側至少保留 3 mm。網頁裡的 6 mm 是保守的設計下限，含線身的實際空間要再看。例子中的角度與間距僅供試擺，不代表建議姿勢。

### 從設定卡還原

1. 先將鍵盤斷電，取下左右鍵盤本體。承托外框以周邊止口定位，本體可直接向上提起。調整時不要抓著 USB-C 線或鍵帽提。
2. 以底板兩側邊的中點連線找水平基準，兩槽中心線為橫軸。由板寬中點往左右量兩組螺絲位置。托架外側的螺絲比轉軸再遠 48 mm。用直尺或游標卡尺核對，螺絲坐在托架的橫梁上。底板 DXF 只含切割輪廓，渲染中的刻度可另貼尺帶。
3. 使托架後緣對準卡上的外轉角，最好用量角器。正值使後端朝中間靠攏。兩支螺絲交替鎖緊，標記位置，重複按壓確認記號沒有移動。螺絲間距固定，單靠兩支螺絲的座標無法讀出外轉角。
4. 托住掌托、將鍵盤翻面。兩個長槽的**靠鍵盤端**為行程 0，螺絲中心沿槽移動 22 mm。橫移的方向和選孔相反，往內移時選兩個支腳上都靠外的孔，往外移時選兩個都靠內的孔。鎖緊前讓兩個支腳都貼平。夾手位置在底下的滑槽，請斷電、卸載後調整。
5. 把鍵盤放回托架，將兩條 USB-C 資料線接電腦或資料集線器。線從後端出，保留鬆弛並固定於桌後。兩手間沒有訊號排線。重新試按再微調。可另存 Grove42-Slide-fit.json 或列印位置卡。這個檔案只記錄裝配尺寸，不傳給鍵盤。手指曲率和改鍵分別使用不同的 JSON。

### 交給製作者

- Slide 改用 slide_l_tray、slide_r_tray **取代** Snap 套件的平放底殼。其餘上部仍用同一手型的 Snap 軟板、軸座、護蓋、墊框、格架、底托、定位架、按鍵和韌體。勿疊加原版掌托增高件或舊斜座。只想自由擺放時，拆掉底板和托架，底殼另裝絕緣防滑墊並留足底部螺絲淨空。此時左右距離和外轉角不再被底板鎖住。
- 底板為 620 × 300 × 3 mm 平整鋁板，四角 R15，全部去毛邊。不沿用小型桌面或隨身鍵盤的尺寸。兩條直槽寬 5.65 mm，兩端圓心距 152 mm。CAD 原點在兩槽之間的中心，底板向使用者延伸 190 mm、向後 110 mm。底部四條 570 × 12 × 7 mm 止滑條的中心在 Y = −170、−24、+24、+90。實物受力後確認壓條不碰桌面。
- 底板下兩根 72 × 19 × 5.5 mm 金屬壓條，每根兩孔相距 48 mm。STEP 為 Ø4.2 mm 導孔，需攻 M5 × 0.8 通牙。每側兩支 M5 × 12 圓頭加 1.0 mm 厚、外徑 10 mm 墊片，由上往下鎖進同一壓條。設計咬合 4.4 mm。螺絲頭高不超過 2.75 mm，壓條下預留 1.5 mm。壓條 STL 只供試配，正式受力件採金屬。
- 每個 84 × 36 mm 凹面掌托底有兩支腳，每腳三個 Ø2.5 mm 導孔。使用可攻牙的實心絕緣件，M3 × 0.5 盲牙，有效牙深至少 5.5 mm，勿穿透。從下方裝 M3 × 12 圓頭，配厚 0.60、外徑 6.9 mm 墊片，預計咬合 5.1 mm。逐件核對孔深與螺絲實長。螺絲頭高不超過 1.85 mm。槽底上方需平整，先驗證試鎖、反覆調整及蠕變。
- 調角托架每側選一，依檔名 foot00、05、10、15、20 辨認。出廠前驗證最外、最內、最大抬高、掌托懸伸、插拔時的底座滑移、翻倒、夾點、負載和磨耗。這些尚無實測。上托定位採止口與重力，運輸時分開收納。避免以底板提起整套組件。

## Assembly notes

Pair this mechanical add-on with a complete Grove42 Snap kit. Replace the two flat trays with slide_l_tray and slide_r_tray. Keep the Snap decks, lids, shims, bed, grid and both USB controllers. Pick one shoe per side. The keyboard drops into a 3.8 mm retaining lip with nominal 0.6 mm side clearance. It lifts off for access. The clamp locks the **shoe** to the sheet. No power or wiring passes through the mount.

Fit four 7 mm runners and two tapped metal bars below the 620 × 300 × 3 mm plate. Drill pilots Ø4.2 in the 5.5 mm bars, tap M5 × 0.8 through. Each shoe takes two M5 × 12 button screws and 1 mm washers, spaced 48 mm on center. Loosen both, slide and rotate each support, then tighten alternately. Measure the pivot from the sheet centerline and the second bolt a further 48 mm outward. Positive yaw angles bring the rear edges in. Set yaw against the back of the shoe with a protractor. Use the printed setup card. Tenting changes by exchanging handed shoes at 0°, 5°, 10°, 15° or 20°.

The two recessed M3 × 12 screws per saddle have 0.60 mm washers. Tap both sets of three Ø2.50 pilots M3 × 0.5 to at least 5.5 mm full thread in solid stock. Do not break through. Travel is 22 mm from the stop closest to the keys. To shift inward by 6 mm, move both fasteners to the outboard tapped holes. Use the inboard holes to shift outward. The palm surface is concave with a nominal 68 mm radius. The print set uses millimeters. Only slide_cut.dxf defines the plate perimeter and slots. Scale markings are optional. File examples are illustrative and untested.

## 選型與參考

| 方法 | 好處 | 限制與取捨 |
| --- | --- | --- |
| 共用底板、直槽與弧槽 | 不必動電路，兩手能分開調寬度與朝向，鎖緊能保留左右相對位置 | 增加桌面占用與高度，需要取下鍵盤本體才能鎖 |
| 可換斜座 | 不靠塑膠轉軸承受所有按壓力，能列印與更換 | 傾角為五段，不能連續旋轉 |
| 各指獨立滑台 | 可以改指列間距和前後錯位，能照顧手指比例差異 | 需分割成多個獨立鍵模組，還要有受保護的內部柔性尾線、應力釋放與移動限位，目前尚未採用 |
| 一體成形曲面軟板 | 每側只有一片軟板，不需逐鍵接線 | 曲率和單手節距在組裝後固定。反覆調整會把負擔轉到橋接區 |

獨立掌托與指群調整可參考 [Svalboard 組裝指南](https://docs.svalboard.com/build/)。分體角度與支腳操作可參考 [ErgoDox EZ](https://ergodox-ez.com/overview) 與 [Dygma](https://support.dygma.com/hc/en-us/articles/22673936081181-How-to-set-up-tenting-on-the-Dygma-keyboards)。姿勢原則參考 [OSHA 鍵盤工作站](https://www.osha.gov/etools/computer-workstations/components/keyboards/)。個體差異很大，沒有預防傷害的保證。這套槽位、壓條、掌托、尺寸運算、檔案和檢查程式由本專案設計。
