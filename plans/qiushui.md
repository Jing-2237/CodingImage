# 秋水园 · 八步绘图提示词

2048 × 1280。秋晨的江南园林，隔水望向双层水榭。天空右上偏暖，暖光擦过檐角、树冠和石栏杆，水面有青灰色的天光。对岸水线约 y=640。水榭靠左居中，曲桥向右接上红枫石岸。老树从左上方探入。保留右下的安静水面给鸳鸯。

下面是[运行计划](qiushui.json)中的分层指令和逐层搜索测试得到的参考页。点击每一步的文件名可查看原画的 Python 实现。原画创作时采用的实景参考另见[绘图记录](../garden/README.md#每层的实景参考与画法)。

## 01　山湖与远岚

`黄山`　`West Lake`　`天目山`

[黄山山脊](https://commons.wikimedia.org/wiki/File:Huangshan_pic_4.jpg) · [西湖的水线](https://commons.wikimedia.org/wiki/File:West_Lake,_Hangzhou_2025.jpg) · [天目山树冠](https://commons.wikimedia.org/wiki/File:20090711_1140_Mount_Tianmu_Park_1031.jpg) · [valley.py](../garden/valley.py)

> 远处山脊如何一重一重变淡，逆光处的雾带在哪里遮住山脚，树梢怎样打破山脊轮廓。
>
> 天空从青灰渐变到浅金，亮区靠近 (1480,175)。三道不同起伏尺度的山脊，远处低对比，近处露出细小树梢。y=630 下方做初始湖面，水纹沿水平方向拉长。

## 02　对岸秋林

`Humble Administrator's Garden`　`Autumn leaf color`　`留园`

[见山楼与秋树](https://commons.wikimedia.org/wiki/File:%E6%8B%99%E6%94%BF%E5%9B%AD%E8%A7%81%E5%B1%B1%E6%A5%BC2024.11_%281%29.jpg) · [枫叶变色](https://commons.wikimedia.org/wiki/File:Momiji_%E7%B4%85%E8%91%89%E3%81%99%E3%82%8B%E3%83%A4%E3%83%9E%E3%83%A2%E3%83%9F%E3%82%B8_B221212.JPG) · [留园树丛](https://commons.wikimedia.org/wiki/File:Lingering_Garden_8.jpg) · [woodland.py](../garden/woodland.py)

> 比较远岸的虚树冠和靠水的实树冠，观察透光孔隙、林下暗带、驳岸与水面的衔接。
>
> 在 y=620 一带种远近两排秋树。远排加入空气色和轻微失焦，近排错开树高和冠幅，树根处接暗灌木及石岸。有机分枝和疏密变化沿整岸连续。

## 03　双层水榭与曲桥

`Master of the Nets Garden`　`拙政园`　`Lingering Garden`

[网师园](https://commons.wikimedia.org/wiki/File:Master_of_the_Nets_Garden_Suzhou.jpg) · [拙政园](https://commons.wikimedia.org/wiki/File:Humble_Administrator%27s_Garden_Suzhou_November_2017_008.jpg) · [留园](https://commons.wikimedia.org/wiki/File:Lingering_Garden.jpg) · [hall.py](../garden/hall.py)

> 分别放大屋脊、檐角、瓦垄、柱间的花窗、临水台基和桥墩。看正面与侧面的屋檐、窗格和栏杆各向哪里收缩。
>
> 建筑范围约 x=260…1310，檐口两头上翘，双层灰瓦互相投影。用明暗面构造粉墙、木窗与圆门。基脚水线 y=740…805。曲桥从 x≈870 接出，在 x≈1310 处转折，右端落在 x≈1790，保持桥身、栏杆和桥墩完整。

如果大场景看不清屋檐，追加检索 `Humble Administrator's Garden::pavilion`。在[这张水榭照片](https://commons.wikimedia.org/wiki/File:Humble_garden_blue_pavilion.jpg)里，对照翘起的檐角、两端细柱、横栏和石柱在水面的交点。

## 04　桥头红枫与湖石

`Acer palmatum::Sekiganji`　`太湖石`　`狮子林`

[红枫](https://commons.wikimedia.org/wiki/File:2014-11-24_Sekiganji_%E7%9F%B3%E9%BE%95%E5%AF%BA_DSCF4738.jpg) · [冠云峰](https://commons.wikimedia.org/wiki/File:Lingering_Garden_-_%E6%B9%96%E7%9F%B3%E5%86%A0%E4%BA%91%E5%B3%B0_20220904.jpg) · [狮子林石岸](https://commons.wikimedia.org/wiki/File:Shizilin001.jpg) · [maples.py](../garden/maples.py)

> 对着光看枫叶的亮橙色外沿和冠心的暗红褐色，比较太湖石孔洞、苔藓和近水边缘的明度。
>
> 在 (1860,748) 左右种两株倾斜的枫树，树冠压住部分远岸。让石块和草丛顺着桥头向画框右下延伸，石岸盖住桥端。保留扩展画幅内完整的树冠。

## 05　左岸老树与草坡

`Ginkgo biloba::during autumn`　`苏州园林`　`Chinese hackberry`

[秋天的银杏](https://commons.wikimedia.org/wiki/File:2014-11-02_12_06_44_Ginkgo_during_autumn_at_the_Ewing_Presbyterian_Church_Cemetery_in_Ewing,_New_Jersey.jpg) · [园林岸景](https://commons.wikimedia.org/wiki/File:Humble_Administrator%27s_Garden_Suzhou_November_2017_006.jpg) · [朴树枝叶](https://commons.wikimedia.org/wiki/File:Celtis_sinensis%3DChinese_Hackberry.jpg) · [oldtree.py](../garden/oldtree.py)

> 看主干扭转形成的脊线、背光处细枝的密度、枝梢黄叶的疏密，以及树根抓进石岸的角度。
>
> 从左下石坡长出深色老树，主干从画外向上弯，稀疏枝叶横过左上角和水榭檐口。保留亮黄叶间的缝隙和逆光透叶。扩展画布，把画框外的树根与枝梢画完整。

## 06　池水、倒影与落叶

`Reflection (physics)`　`西湖`　`Jichang Garden`

[倒影对称轴](https://commons.wikimedia.org/wiki/File:Mount_Hood_reflected_in_Mirror_Lake,_Oregon.jpg) · [西湖水面](https://commons.wikimedia.org/wiki/File:West_Lake,_Hangzhou_2025.jpg) · [寄畅园](https://commons.wikimedia.org/wiki/File:Jichang_Royal_Garden.jpg) · [water.py](../garden/water.py)

> 对照实景中岸线和镜像的相接位置。区分桥下暗面、远岸的细水波与近水的长波，核对倒影随距离衰减的方式。
>
> 只从已画的五层读取像素。按各自接水线独立反射，不能把整张画一起上下翻转。远岸 y≈644，建筑与曲桥使用分段水线。加多尺度水平波纹、吸收色、碎亮反光与落叶。把池水放在山湖和对岸秋林之间。

## 07　水面晨雾

`Mist::Morning mist`　`Sea smoke::SeaSmoke`　`Mist::Chambord`

[水边晨雾](https://commons.wikimedia.org/wiki/File:Morning_mist_-_panoramio_-_Henrik_Heino.jpg) · [水面蒸汽](https://commons.wikimedia.org/wiki/File:SeaSmoke.jpg) · [建筑前的雾层](https://commons.wikimedia.org/wiki/File:Chambord_au_lever_du_jour.jpg) · [vapor.py](../garden/vapor.py)

> 看水汽怎样贴着暗水拉开，亮墙前和树荫下的雾在色温及透明度上有什么差异。
>
> 在 y=640…990 之间铺几绺不连续的贴水雾，局部用卷动噪声扰动边界。暗处灰蓝、斜光下暖金，留出能看清桥墩与倒影的空隙。

## 08　游水鸳鸯与尾波

`Mandarin duck`　`Central Park mandarin duck`　`鸳鸯`

[鸳鸯体型](https://commons.wikimedia.org/wiki/File:Pair_of_mandarin_ducks.jpg) · [雄鸟翼羽](https://commons.wikimedia.org/wiki/File:Mandarin_duck_in_Central_Park_%2830055%29.jpg) · [游水姿态](https://commons.wikimedia.org/wiki/File:Aix_galericulata_%28wild_living_in_Warsaw%29.JPG) · [duck.py](../garden/duck.py)

> 辨认雄鸳鸯的白眉、红喙、眼后长纹、橙色帆羽与身体的吃水线。确认游动方向和波纹的开角。
>
> 雄鸳鸯朝左，在 (1412,1154) 附近与水面相接。先放大绘制头、胸腹和橙色帆羽，再缩小到约 170 像素宽。尾波向右散开，脚下短倒影随水纹破碎。鸟、倒影和尾波属于同一个可移动单元。
