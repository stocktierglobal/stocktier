/* StockTier Global — static page language switch (EN / KO / JA / ZH / ID) + 繁體(zh-Hant) toggle
   Guides and stock pages carry Korean, English, Japanese and Simplified Chinese text inline (data-lang spans);
   Indonesian selection shows the English text with a notice. When Chinese is selected, a 繁 toggle converts
   the displayed Chinese text to Traditional Chinese (default on for /hk/ pages). */
(function () {
  'use strict';
  var KEY = 'stg_lang';
  var LEGACY_KEY = 'stg_site_lang';
  var HANT_KEY = 'stg_hant';
  var LANGS = ['en', 'ko', 'ja', 'zh', 'id'];
  var NOTE = {
    id: 'Halaman panduan ini saat ini tersedia dalam bahasa Korea, Inggris, Jepang, dan Mandarin (teks Inggris ditampilkan untuk pilihan Bahasa Indonesia). Papan tier tersedia dalam Bahasa Indonesia.'
  };
  /* Simplified → Traditional single-character map (same table as stocktier/src/zh_hant.py) */
  var HANT_S = '万与丑专业丛东丝丢两严丧个丰临为丽举么义乌乐乔习乡书买乱争于亏云亘亚产亩亲亵亸亿仅仆从仑仓仪们价众优伙会伛伞伟传伡伣伤伥伦伧伪伫体余佣佥侠侣侥侦侧侨侩侪侬侭俣俦俨俩俪俫俭债倾偬偻偾偿傤傥傧储傩儿兑兖党兰关兴兹养兽冁内冈册写军农冯冲决况冻净凄准凉减凑凛几凤凫凭凯凶击凿刍划刘则刚创删别刬刭刹刽刾刿剀剂剐剑剥剧劝办务劢动励劲劳势勋勚匀匦匮区医华协单卖占卢卤卧卫却卺厂厅历厉压厌厍厐厕厘厢厣厦厨厩厮县叁参叆叇双发变叙叠台叶号叹叽吁吃后吓吕吗吣吨听启吴呐呒呓呕呖呗员呙呛呜咏咙咛咝咤咨咸响哑哒哓哔哕哗哙哜哝哟唇唛唝唠唡唢唤啧啬啭啮啯啰啴啸喂喷喽喾嗫嗳嘘嘤嘱噜嚣团园囱围囵国图圆圣圹场坏块坚坛坜坝坞坟坠垄垅垆垒垦垩垫垭垯垱垲垴埘埙埚堑堕塆墙壮声壳壶壸处备复够头夸夹夺奁奂奋奖奥妆妇妈妩妪妫姗姹娄娅娆娇娈娱娲娴婳婴婵婶媪媭嫒嫔嫱嬷孙学孪宁宝实宠审宪宫宽宾寝对寻导寿将尔尘尝尧尴尸尽层屃屉届属屡屦屿岁岂岖岗岘岚岛岩岭岳岽岿峃峄峡峣峤峥峦峰崂崃崄崭嵘嵚嵝巅巩巯币帅师帏帐帘帜带帧帮帱帻帼幂干并广庄庆床庐庑库应庙庞废庼廪开异弃弑张弥弪弯弹强归当录彟彦彨彻征径徕忆忏忧忾怀态怂怃怄怅怆怜总怼怿恋恒恳恶恸恹恺恻恼恽悦悫悬悭悮悯惊惧惨惩惫惬惭惮惯愠愤愦愿慑慭懑懒懔戆戋戏戗战戬戯户扑托执扩扪扫扬扰抚抛抟抠抡抢护报担拟拢拣拥拦拧拨择挂挚挛挜挝挞挟挠挡挢挣挤挥挦捝捞损捡换捣据掳掴掷掸掺掼揽揾揿搀搁搂搄搅携摄摅摆摇摈摊撄撑撵撷撸撺擜擞攒敌敚敛敩数斋斓斗斩断无旧时旷旸昙昵昼昽显晋晒晓晔晕晖暂暧术朴机杀杂权杠条来杨杩杰极构枞枢枣枥枧枨枪枫枭柜柠柽栀栅标栈栉栊栋栌栎栏树栖栗样栾桠桡桢档桤桥桦桧桨桩桪梦梼梾梿检棁棂椁椝椟椠椢椤椫椭椮楼榄榅榇榈榉榝槚槛槟槠横樯樱橥橱橹橼檩欢欤欧歼殁殇残殒殓殚殡殴毁毂毕毙毡毵氇气氢氩氲汇汉汤汹沟没沣沤沥沦沧沨沩沪泞泪泶泷泸泺泻泼泽泾洁洒洼浃浅浆浇浈浉浊测浍济浏浐浑浒浓浔浕涂涌涚涛涝涞涟涠涡涢涣涤润涧涨涩淀渊渌渍渎渐渑渔渖渗温游湾湿溁溃溅溆溇滗滚滞滟滠满滢滤滥滦滨滩滪漤潆潇潋潍潜潴澛澜濑濒灏灭灯灵灶灾灿炀炉炖炜炝点炼炽烁烂烃烛烟烦烧烨烩烫烬热焕焖焘煴熏爱爷牍牦牵牺犊状犷犸犹狈狝狞独狭狮狯狰狱狲猃猎猕猡猪猫猬献獭玑玙玚玛玮环现玱玺珐珑珰珲琎琏琐琼瑶瑷瑸璎瓒瓮瓯电画畅畴疖疗疟疠疡疬疭疮疯疱疴痈痉痒痖痨痪痫痳痴瘅瘆瘗瘘瘪瘫瘾瘿癞癣癫皂皑皱皲盏盐监盖盗盘眍眦眬睁睐睑瞆瞒瞩矫矶矾矿砀码砖砗砚砜砺砻砾础硁硕硖硗硙硚确硵硷碍碛碜碱礼祃祎祢祯祷祸禀禄禅离秃秆种秘积称秽秾稆税稣稳穑穞穷窃窍窎窑窜窝窥窦窭竖竞笃笋笔笕笺笼笾筑筚筛筜筝筹筼签筿简箓箦箧箨箩箪箫篑篓篮篯篱簖籁籴类籼粜粝粤粪粮粽糁糇糍紧絷緼縆纟纠纡红纣纤纥约级纨纩纪纫纬纭纮纯纰纱纲纳纴纵纶纷纸纹纺纻纼纽纾线绀绁绂练组绅细织终绉绊绋绌绍绎经绐绑绒结绔绕绖绗绘给绚绛络绝绞统绠绡绢绣绤绥绦继绨绩绪绫绬续绮绯绰绱绲绳维绵绶绷绸绹绺绻综绽绾绿缀缁缂缃缄缅缆缇缈缉缊缋缌缍缎缏缐缑缒缓缔缕编缗缘缙缚缛缜缝缞缟缠缡缢缣缤缥缦缧缨缩缪缫缬缭缮缯缰缱缲缳缴缵罂网罗罚罢罴羁羟羡群翘翙翚耢耧耸耻聂聋职聍联聩聪肃肠肤肮肴肾肿胀胁胆胜胧胨胪胫胶脉脍脏脐脑脓脔脚脱脶脸腊腌腘腭腻腼腽腾膑膻臜舆舣舰舱舻艰艳艺节芈芗芜芦苁苇苈苋苌苍苎苏苧苹范茎茏茑茔茕茧荆荐荙荚荛荜荝荞荟荠荡荣荤荥荦荧荨荩荪荫荬荭荮药莅莱莲莳莴莶获莸莹莺莼萚萝萤营萦萧萨葱蒀蒇蒉蒋蒌蒏蓝蓟蓠蓣蓥蓦蔂蔷蔹蔺蔼蕰蕲蕴薮藓藴蘖虏虑虚虫虬虮虱虽虾虿蚀蚁蚂蚃蚕蚝蚬蛊蛎蛏蛮蛰蛱蛲蛳蛴蜕蜗蜡蝇蝈蝉蝎蝼蝾螀螨蟏衅衔补衬衮袄袅袆袜袭袯装裆裈裢裣裤裥褛褴襕见观觃规觅视觇览觉觊觋觌觍觎觏觐觑觞触觯訚詟誉誊讠计订讣认讥讦讧讨让讪讫讬训议讯记讱讲讳讴讵讶讷许讹论讻讼讽设访诀证诂诃评诅识诇诈诉诊诋诌词诎诏诐译诒诓诔试诖诗诘诙诚诛诜话诞诟诠诡询诣诤该详诧诨诩诪诫诬语诮误诰诱诲诳说诵诶请诸诹诺读诼诽课诿谀谁谂调谄谅谆谇谈谉谊谋谌谍谎谏谐谑谒谓谔谕谖谗谘谙谚谛谜谝谞谟谠谡谢谣谤谥谦谧谨谩谪谫谬谭谮谯谰谱谲谳谴谵谶豮贝贞负贠贡财责贤败账货质贩贪贫贬购贮贯贰贱贲贳贴贵贶贷贸费贺贻贼贽贾贿赀赁赂赃资赅赆赇赈赉赊赋赌赍赎赏赐赑赒赓赔赕赖赗赘赙赚赛赜赝赞赟赠赡赢赣赪赵赶趋趱趸跃跄跖跞践跶跷跸跹跻踊踌踪踬踯蹑蹒蹰蹿躏躜躯輼车轧轨轩轪轫转轭轮软轰轱轲轳轴轵轶轷轸轹轺轻轼载轾轿辀辁辂较辄辅辆辇辈辉辊辋辌辍辎辏辐辑辒输辔辕辖辗辘辙辚辞辟辩辫边辽达迁过迈运还这进远违连迟迩迳迹适选逊递逦逻遗遥邓邝邬邮邹邺邻郁郏郐郑郓郦郧郸酂酝酦酱酽酾酿醖采释里鉴銮錾钅钆钇针钉钊钋钌钍钎钏钐钑钒钓钔钕钖钗钘钙钚钛钜钝钞钟钠钡钢钣钤钥钦钧钨钩钪钫钬钭钮钯钰钱钲钳钴钵钶钷钸钹钺钻钼钽钾钿铀铁铂铃铄铅铆铇铈铉铊铋铌铍铎铏铐铑铒铓铔铕铖铗铘铙铚铛铜铝铞铟铠铡铢铣铤铥铦铧铨铩铪铫铬铭铮铯铰铱铲铳铴铵银铷铸铹铺铻铼铽链铿销锁锂锃锄锅锆锇锈锉锊锋锌锍锎锏锐锑锒锓锔锕锖锗锘错锚锛锜锝锞锟锠锡锢锣锤锥锦锧锨锩锪锫锬锭键锯锰锱锲锳锴锵锶锷锸锹锺锻锼锽锾锿镀镁镂镃镄镅镆镇镈镉镊镋镌镍镎镏镐镑镒镓镔镕镖镗镘镙镚镛镜镝镞镟镠镡镢镣镤镥镦镧镨镩镪镫镬镭镮镯镰镱镲镳镴镵镶长门闩闪闫闬闭问闯闰闱闲闳间闵闶闷闸闹闺闻闼闽闾闿阀阁阂阃阄阅阆阇阈阉阊阋阌阍阎阏阐阑阒阓阔阕阖阗阘阙阚阛队阳阴阵阶际陆陇陈陉陕陦陧陨险随隐隶隽难雇雏雠雳雾霁霉霡霭靓靔静靥鞑鞒鞯鞲韦韧韨韩韪韫韬韵页顶顷顸项顺须顼顽顾顿颀颁颂颃预颅领颇颈颉颊颋颌颍颎颏颐频颒颓颔颕颖颗题颙颚颛颜额颞颟颠颡颢颣颤颥颦颧风飏飐飑飒飓飔飕飖飗飘飙飚飞飨餍饣饤饥饦饧饨饩饪饫饬饭饮饯饰饱饲饳饴饵饶饷饸饹饺饻饼饽饾饿馀馁馂馃馄馅馆馇馈馉馊馋馌馍馎馏馐馑馒馓馔馕马驭驮驯驰驱驲驳驴驵驶驷驸驹驺驻驼驽驾驿骀骁骂骃骄骅骆骇骈骉骊骋验骍骎骏骐骑骒骓骔骕骖骗骘骙骚骛骜骝骞骟骠骡骢骣骤骥骦骧髅髋髌鬓鬶魇魉鱼鱽鱾鱿鲀鲁鲂鲃鲄鲅鲆鲇鲈鲉鲊鲋鲌鲍鲎鲏鲐鲑鲒鲓鲔鲕鲖鲗鲘鲙鲚鲛鲜鲝鲞鲟鲠鲡鲢鲣鲤鲥鲦鲧鲨鲩鲪鲫鲬鲭鲮鲯鲰鲱鲲鲳鲴鲵鲶鲷鲸鲹鲺鲻鲼鲽鲾鲿鳀鳁鳂鳃鳄鳅鳆鳇鳈鳉鳊鳋鳌鳍鳎鳏鳐鳑鳒鳓鳔鳕鳖鳗鳘鳙鳚鳛鳜鳝鳞鳟鳠鳡鳢鳣鳤鸟鸠鸡鸢鸣鸤鸥鸦鸧鸨鸩鸪鸫鸬鸭鸮鸯鸰鸱鸲鸳鸴鸵鸶鸷鸸鸹鸺鸻鸼鸽鸾鸿鹀鹁鹂鹃鹄鹅鹆鹇鹈鹉鹊鹋鹌鹍鹎鹏鹐鹑鹒鹓鹔鹕鹖鹗鹘鹙鹚鹛鹜鹝鹞鹟鹠鹡鹢鹣鹤鹥鹦鹧鹨鹩鹪鹫鹬鹭鹮鹯鹰鹱鹲鹳鹴鹾麦麸麹麺麽黄黉黡黩黪黾鼋鼌鼍鼗鼹齐齑齿龀龁龂龃龄龅龆龇龈龉龊龋龌龙龚龛龟鿎鿏鿒鿔鿭';
  var HANT_T = '萬與醜專業叢東絲丟兩嚴喪個豐臨爲麗舉麼義烏樂喬習鄉書買亂爭於虧雲亙亞產畝親褻嚲億僅僕從侖倉儀們價衆優夥會傴傘偉傳俥俔傷倀倫傖僞佇體餘傭僉俠侶僥偵側僑儈儕儂儘俁儔儼倆儷倈儉債傾傯僂僨償儎儻儐儲儺兒兌兗黨蘭關興茲養獸囅內岡冊寫軍農馮衝決況凍淨悽準涼減湊凜幾鳳鳧憑凱兇擊鑿芻劃劉則剛創刪別剗剄剎劊㓨劌剴劑剮劍剝劇勸辦務勱動勵勁勞勢勳勩勻匭匱區醫華協單賣佔盧滷臥衛卻巹廠廳歷厲壓厭厙龎廁釐廂厴廈廚廄廝縣叄參靉靆雙發變敘疊臺葉號嘆嘰籲喫後嚇呂嗎唚噸聽啓吳吶嘸囈嘔嚦唄員咼嗆嗚詠嚨嚀噝吒諮鹹響啞噠嘵嗶噦譁噲嚌噥喲脣嘜嗊嘮啢嗩喚嘖嗇囀齧嘓囉嘽嘯餵噴嘍嚳囁噯噓嚶囑嚕囂團園囪圍圇國圖圓聖壙場壞塊堅壇壢壩塢墳墜壟壠壚壘墾堊墊埡墶壋塏堖塒壎堝塹墮壪牆壯聲殼壺壼處備復夠頭誇夾奪奩奐奮獎奧妝婦媽嫵嫗嬀姍奼婁婭嬈嬌孌娛媧嫺嫿嬰嬋嬸媼嬃嬡嬪嬙嬤孫學孿寧寶實寵審憲宮寬賓寢對尋導壽將爾塵嘗堯尷屍盡層屓屜屆屬屢屨嶼歲豈嶇崗峴嵐島巖嶺嶽崬巋嶨嶧峽嶢嶠崢巒峯嶗崍嶮嶄嶸嶔嶁巔鞏巰幣帥師幃帳簾幟帶幀幫幬幘幗冪幹並廣莊慶牀廬廡庫應廟龐廢廎廩開異棄弒張彌弳彎彈強歸當錄彠彥彲徹徵徑徠憶懺憂愾懷態慫憮慪悵愴憐總懟懌戀恆懇惡慟懨愷惻惱惲悅愨懸慳悞憫驚懼慘懲憊愜慚憚慣慍憤憒願懾憖懣懶懍戇戔戲戧戰戩戱戶撲託執擴捫掃揚擾撫拋摶摳掄搶護報擔擬攏揀擁攔擰撥擇掛摯攣掗撾撻挾撓擋撟掙擠揮撏挩撈損撿換搗據擄摑擲撣摻摜攬搵撳攙擱摟揯攪攜攝攄擺搖擯攤攖撐攆擷擼攛㩵擻攢敵敓斂斆數齋斕鬥斬斷無舊時曠暘曇暱晝曨顯晉曬曉曄暈暉暫曖術樸機殺雜權槓條來楊榪傑極構樅樞棗櫪梘棖槍楓梟櫃檸檉梔柵標棧櫛櫳棟櫨櫟欄樹棲慄樣欒椏橈楨檔榿橋樺檜槳樁樳夢檮棶槤檢梲欞槨槼櫝槧槶欏樿橢槮樓欖榲櫬櫚櫸樧檟檻檳櫧橫檣櫻櫫櫥櫓櫞檁歡歟歐殲歿殤殘殞殮殫殯毆毀轂畢斃氈毿氌氣氫氬氳匯漢湯洶溝沒灃漚瀝淪滄渢潙滬濘淚澩瀧瀘濼瀉潑澤涇潔灑窪浹淺漿澆湞溮濁測澮濟瀏滻渾滸濃潯濜塗湧涗濤澇淶漣潿渦溳渙滌潤澗漲澀澱淵淥漬瀆漸澠漁瀋滲溫遊灣溼濚潰濺漵漊潷滾滯灩灄滿瀅濾濫灤濱灘澦灠瀠瀟瀲濰潛瀦瀂瀾瀨瀕灝滅燈靈竈災燦煬爐燉煒熗點煉熾爍爛烴燭煙煩燒燁燴燙燼熱煥燜燾熅燻愛爺牘犛牽犧犢狀獷獁猶狽獮獰獨狹獅獪猙獄猻獫獵獼玀豬貓蝟獻獺璣璵瑒瑪瑋環現瑲璽琺瓏璫琿璡璉瑣瓊瑤璦璸瓔瓚甕甌電畫暢疇癤療瘧癘瘍癧瘲瘡瘋皰痾癰痙癢瘂癆瘓癇痲癡癉瘮瘞瘻癟癱癮癭癩癬癲皁皚皺皸盞鹽監蓋盜盤瞘眥矓睜睞瞼瞶瞞矚矯磯礬礦碭碼磚硨硯碸礪礱礫礎硜碩硤磽磑礄確磠礆礙磧磣鹼禮禡禕禰禎禱禍稟祿禪離禿稈種祕積稱穢穠穭稅穌穩穡穭窮竊竅窵窯竄窩窺竇窶豎競篤筍筆筧箋籠籩築篳篩簹箏籌篔籤篠簡籙簀篋籜籮簞簫簣簍籃籛籬籪籟糴類秈糶糲粵糞糧糉糝餱餈緊縶縕緪糹糾紆紅紂纖紇約級紈纊紀紉緯紜紘純紕紗綱納紝縱綸紛紙紋紡紵紖紐紓線紺紲紱練組紳細織終縐絆紼絀紹繹經紿綁絨結絝繞絰絎繪給絢絳絡絕絞統綆綃絹繡綌綏絛繼綈績緒綾緓續綺緋綽鞝緄繩維綿綬繃綢綯綹綣綜綻綰綠綴緇緙緗緘緬纜緹緲緝縕繢緦綞緞緶線緱縋緩締縷編緡緣縉縛縟縝縫縗縞纏縭縊縑繽縹縵縲纓縮繆繅纈繚繕繒繮繾繰繯繳纘罌網羅罰罷羆羈羥羨羣翹翽翬耮耬聳恥聶聾職聹聯聵聰肅腸膚骯餚腎腫脹脅膽勝朧腖臚脛膠脈膾髒臍腦膿臠腳脫腡臉臘醃膕齶膩靦膃騰臏羶臢輿艤艦艙艫艱豔藝節羋薌蕪蘆蓯葦藶莧萇蒼薴蘇薴蘋範莖蘢蔦塋煢繭荊薦薘莢蕘蓽萴蕎薈薺蕩榮葷滎犖熒蕁藎蓀蔭蕒葒葤藥蒞萊蓮蒔萵薟獲蕕瑩鶯蓴蘀蘿螢營縈蕭薩蔥蒕蕆蕢蔣蔞醟藍薊蘺蕷鎣驀虆薔蘞藺藹薀蘄蘊藪蘚蘊櫱虜慮虛蟲虯蟣蝨雖蝦蠆蝕蟻螞蠁蠶蠔蜆蠱蠣蟶蠻蟄蛺蟯螄蠐蛻蝸蠟蠅蟈蟬蠍螻蠑螿蟎蠨釁銜補襯袞襖嫋褘襪襲襏裝襠褌褳襝褲襉褸襤襴見觀覎規覓視覘覽覺覬覡覿覥覦覯覲覷觴觸觶誾讋譽謄訁計訂訃認譏訐訌討讓訕訖託訓議訊記訒講諱謳詎訝訥許訛論訩訟諷設訪訣證詁訶評詛識詗詐訴診詆謅詞詘詔詖譯詒誆誄試詿詩詰詼誠誅詵話誕詬詮詭詢詣諍該詳詫諢詡譸誡誣語誚誤誥誘誨誑說誦誒請諸諏諾讀諑誹課諉諛誰諗調諂諒諄誶談讅誼謀諶諜謊諫諧謔謁謂諤諭諼讒諮諳諺諦謎諞諝謨讜謖謝謠謗諡謙謐謹謾謫譾謬譚譖譙讕譜譎讞譴譫讖豶貝貞負貟貢財責賢敗賬貨質販貪貧貶購貯貫貳賤賁貰貼貴貺貸貿費賀貽賊贄賈賄貲賃賂贓資賅贐賕賑賚賒賦賭齎贖賞賜贔賙賡賠賧賴賵贅賻賺賽賾贗贊贇贈贍贏贛赬趙趕趨趲躉躍蹌蹠躒踐躂蹺蹕躚躋踴躊蹤躓躑躡蹣躕躥躪躦軀轀車軋軌軒軑軔轉軛輪軟轟軲軻轤軸軹軼軤軫轢軺輕軾載輊轎輈輇輅較輒輔輛輦輩輝輥輞輬輟輜輳輻輯轀輸轡轅轄輾轆轍轔辭闢辯辮邊遼達遷過邁運還這進遠違連遲邇逕跡適選遜遞邐邏遺遙鄧鄺鄔郵鄒鄴鄰鬱郟鄶鄭鄆酈鄖鄲酇醞醱醬釅釃釀醞採釋裏鑑鑾鏨釒釓釔針釘釗釙釕釷釺釧釤鈒釩釣鍆釹鍚釵鈃鈣鈈鈦鉅鈍鈔鍾鈉鋇鋼鈑鈐鑰欽鈞鎢鉤鈧鈁鈥鈄鈕鈀鈺錢鉦鉗鈷鉢鈳鉕鈽鈸鉞鑽鉬鉭鉀鈿鈾鐵鉑鈴鑠鉛鉚鉋鈰鉉鉈鉍鈮鈹鐸鉶銬銠鉺鋩錏銪鋮鋏鋣鐃銍鐺銅鋁銱銦鎧鍘銖銑鋌銩銛鏵銓鎩鉿銚鉻銘錚銫鉸銥鏟銃鐋銨銀銣鑄鐒鋪鋙錸鋱鏈鏗銷鎖鋰鋥鋤鍋鋯鋨鏽銼鋝鋒鋅鋶鐦鐧銳銻鋃鋟鋦錒錆鍺鍩錯錨錛錡鍀錁錕錩錫錮鑼錘錐錦鑕鍁錈鍃錇錟錠鍵鋸錳錙鍥鍈鍇鏘鍶鍔鍤鍬鍾鍛鎪鍠鍰鎄鍍鎂鏤鎡鐨鎇鏌鎮鎛鎘鑷钂鐫鎳鎿鎦鎬鎊鎰鎵鑌鎔鏢鏜鏝鏍鏰鏞鏡鏑鏃鏇鏐鐔钁鐐鏷鑥鐓鑭鐠鑹鏹鐙鑊鐳鐶鐲鐮鐿鑔鑣鑞鑱鑲長門閂閃閆閈閉問闖閏闈閒閎間閔閌悶閘鬧閨聞闥閩閭闓閥閣閡閫鬮閱閬闍閾閹閶鬩閿閽閻閼闡闌闃闠闊闋闔闐闒闕闞闤隊陽陰陣階際陸隴陳陘陝隯隉隕險隨隱隸雋難僱雛讎靂霧霽黴霢靄靚靝靜靨韃鞽韉韝韋韌韍韓韙韞韜韻頁頂頃頇項順須頊頑顧頓頎頒頌頏預顱領頗頸頡頰頲頜潁熲頦頤頻頮頹頷頴穎顆題顒顎顓顏額顳顢顛顙顥纇顫顬顰顴風颺颭颮颯颶颸颼颻飀飄飆飈飛饗饜飠飣飢飥餳飩餼飪飫飭飯飲餞飾飽飼飿飴餌饒餉餄餎餃餏餅餑餖餓餘餒餕餜餛餡館餷饋餶餿饞饁饃餺餾饈饉饅饊饌饢馬馭馱馴馳驅馹駁驢駔駛駟駙駒騶駐駝駑駕驛駘驍罵駰驕驊駱駭駢驫驪騁驗騂駸駿騏騎騍騅騌驌驂騙騭騤騷騖驁騮騫騸驃騾驄驏驟驥驦驤髏髖髕鬢鬹魘魎魚魛魢魷魨魯魴䰾魺鮁鮃鮎鱸鮋鮓鮒鮊鮑鱟鮍鮐鮭鮚鮳鮪鮞鮦鰂鮜鱠鱭鮫鮮鮺鯗鱘鯁鱺鰱鰹鯉鰣鰷鯀鯊鯇鮶鯽鯒鯖鯪鯕鯫鯡鯤鯧鯝鯢鯰鯛鯨鰺鯴鯔鱝鰈鰏鱨鯷鰮鰃鰓鱷鰍鰒鰉鰁鱂鯿鰠鰲鰭鰨鰥鰩鰟鰜鰳鰾鱈鱉鰻鰵鱅䲁鰼鱖鱔鱗鱒鱯鱤鱧鱣䲘鳥鳩雞鳶鳴鳲鷗鴉鶬鴇鴆鴣鶇鸕鴨鴞鴦鴒鴟鴝鴛鷽鴕鷥鷙鴯鴰鵂鴴鵃鴿鸞鴻鵐鵓鸝鵑鵠鵝鵒鷳鵜鵡鵲鶓鵪鵾鵯鵬鵮鶉鶊鵷鷫鶘鶡鶚鶻鶖鷀鶥鶩鷊鷂鶲鶹鶺鷁鶼鶴鷖鸚鷓鷚鷯鷦鷲鷸鷺䴉鸇鷹鸌鸏鸛鸘鹺麥麩麴麪麼黃黌黶黷黲黽黿鼂鼉鞀鼴齊齏齒齔齕齗齟齡齙齠齜齦齬齪齲齷龍龔龕龜䃮䥑鿓鎶鉨';
  var HANT_MAP = {};
  for (var hi = 0; hi < HANT_S.length; hi++) HANT_MAP[HANT_S.charAt(hi)] = HANT_T.charAt(hi);
  function toHant(text) {
    if (!text) return text;
    var out = '';
    for (var i = 0; i < text.length; i++) { var c = text.charAt(i); out += HANT_MAP[c] || c; }
    return out;
  }
  function norm(l) { return LANGS.indexOf(l) >= 0 ? l : 'en'; }
  function contentLang(l) { return l === 'id' ? 'en' : l; }
  /* First-visit browser language detection (same mapping as the main tier board script):
     ko → ko, ja → ja, id/in → id, zh-TW/HK/MO/Hant → zh + Traditional, other zh → zh, en → en, else EN fallback. */
  function detectBrowserLocale() {
    var list = [];
    try {
      if (navigator.languages && navigator.languages.length) list = Array.prototype.slice.call(navigator.languages);
      else if (navigator.language) list = [navigator.language];
    } catch (e) {}
    for (var i = 0; i < list.length; i++) {
      var tag = String(list[i] || '').toLowerCase().replace(/_/g, '-');
      if (!tag) continue;
      var pri = tag.split('-')[0];
      if (pri === 'ko') return { lang: 'ko', hant: false };
      if (pri === 'ja') return { lang: 'ja', hant: false };
      if (pri === 'id' || pri === 'in') return { lang: 'id', hant: false };
      if (pri === 'zh') return { lang: 'zh', hant: /^zh-(hant|tw|hk|mo)(-|$)/.test(tag) };
      if (pri === 'en') return { lang: 'en', hant: false };
    }
    return { lang: 'en', hant: false };
  }

  var hantPref = null;
  try { hantPref = localStorage.getItem(HANT_KEY); } catch (e) {}
  var pathIsHk = /^\/hk\//.test(location.pathname || '');
  var autoHant = false;  // browser zh-Hant auto-detection — never written to localStorage
  var hantOn = false;   // resolved in setLang()
  function resolveHant(lang, explicit) {
    if (explicit === '1') return true;
    if (explicit === '0') return false;
    if (hantPref === '1') return true;
    if (hantPref === '0') return false;
    if (lang === 'zh' && autoHant) return true;
    return lang === 'zh' && pathIsHk;
  }

  /* Put ?lang= before any #hash so anchor links keep working (methodology/?lang=ko#levels). */
  function withLang(href, lang, hant) {
    var h = String(href || '');
    var hash = '';
    var hi = h.indexOf('#');
    if (hi >= 0) { hash = h.slice(hi); h = h.slice(0, hi); }
    var base = h.replace(/([?&])lang=(ko|en|ja|zh|id)(&|$)/, function (m, p1, p2, p3) { return p3 ? p1 : ''; }).replace(/[?&]$/, '');
    base = base.replace(/([?&])hant=[01](&|$)/, function (m, p1, p2) { return p2 ? p1 : ''; }).replace(/[?&]$/, '');
    var extra = '';
    if (lang !== 'en') extra += (base.indexOf('?') >= 0 || (base + extra).indexOf('?') >= 0 ? '&' : '?') + 'lang=' + lang;
    if (lang === 'zh' && hant) extra += ((base + extra).indexOf('?') >= 0 ? '&' : '?') + 'hant=1';
    return base + extra + hash;
  }
  function syncAppLinks(lang, hant) {
    var as = document.querySelectorAll('a[href*="index.html?market="], a[href*="index.html?lang="]');
    for (var i = 0; i < as.length; i++) {
      var h = as[i].getAttribute('href') || '';
      if (lang === 'en' && !/[?&]market=/.test(h)) { as[i].setAttribute('href', withLang(h, 'en', false)); continue; }
      as[i].setAttribute('href', withLang(h, lang, hant));
    }
  }
  function syncLocalLinks(lang, hant) {
    var as = document.querySelectorAll('main a[href], footer a[href], nav a[href]');
    for (var i = 0; i < as.length; i++) {
      var h = as[i].getAttribute('href') || '';
      if (/^(https?:|mailto:|tel:|#|data:|javascript:)/i.test(h)) continue;
      if (h.indexOf('index.html') >= 0) continue;
      as[i].setAttribute('href', withLang(h, lang, hant));
    }
  }
  function syncAriaLabels() {
    var els = document.querySelectorAll('[data-aria-ko]');
    for (var i = 0; i < els.length; i++) {
      var ko = els[i].getAttribute('data-aria-ko') || '';
      var en = els[i].getAttribute('data-aria-en') || ko;
      els[i].setAttribute('aria-label', contentLang(document.documentElement.lang || 'en') === 'en' ? en : ko);
    }
  }
  function showNote(lang) {
    var old = document.querySelector('.lang-note');
    if (old) old.parentNode.removeChild(old);
    if (!NOTE[lang]) return;
    var main = document.querySelector('main');
    if (!main) return;
    if (main.querySelector('[data-lang="id"]')) return;  /* full Indonesian body present */
    var d = document.createElement('div');
    d.className = 'lang-note';
    d.textContent = NOTE[lang];
    main.insertBefore(d, main.firstChild);
  }
  /* 繁體 conversion of visible text nodes (original text is kept so the toggle is reversible) */
  var textNodes = null;
  function collectText() {
    if (textNodes) return textNodes;
    textNodes = [];
    if (!document.createTreeWalker) return textNodes;
    var w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, {
      acceptNode: function (n) {
        var p = n.parentNode;
        if (!p || /^(SCRIPT|STYLE|TEXTAREA|NOSCRIPT)$/.test(p.nodeName)) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      }
    }, false);
    var n;
    while ((n = w.nextNode())) textNodes.push([n, n.nodeValue]);
    return textNodes;
  }
  function applyHant() {
    var list = collectText();
    var on = (document.documentElement.lang === 'zh') && hantOn;
    for (var i = 0; i < list.length; i++) {
      var n = list[i][0], o = list[i][1];
      if (!n.parentNode) continue;
      n.nodeValue = on ? toHant(o) : o;
    }
  }
  function setHant(on, explicit) {
    hantOn = !!on;
    if (explicit) { try { localStorage.setItem(HANT_KEY, hantOn ? '1' : '0'); } catch (e) {} }
    var btns = document.querySelectorAll('[data-set-hant]');
    for (var i = 0; i < btns.length; i++) btns[i].setAttribute('aria-pressed', hantOn ? 'true' : 'false');
    applyHant();
    layoutRangeBars();
    if (i18nPack) {
      /* 繁體 토글 때는 언어팩 내용도 다시 변환 */
      textNodes = null;
      applyI18nPack();
    }
    var cur = norm(document.documentElement.lang || 'en');
    var tt = document.querySelector('title[data-ko]');
    if (tt) { var tb = cur === 'en' || cur === 'id' ? tt.getAttribute('data-en') : (tt.getAttribute('data-' + cur) || tt.getAttribute('data-ko')); document.title = (cur === 'zh' && hantOn) ? toHant(tb) : tb; }
    var md = document.querySelector('meta[name="description"][data-ko]');
    if (md) { var db = cur === 'en' || cur === 'id' ? md.getAttribute('data-en') : (md.getAttribute('data-' + cur) || md.getAttribute('data-ko')); md.setAttribute('content', (cur === 'zh' && hantOn) ? toHant(db) : db); }
    syncAppLinks(cur, hantOn);
    syncLocalLinks(cur, hantOn);
  }
  /* ---------- Reference range bar label layout (stock pages · same algorithm as the tier board card) ----------
     Places the four labels (exit / support / now / resistance) left→right in real price order so that a close
     below the support band still keeps the NOW label beside its pin, and shrinks label type slightly when the
     row cannot fit (long KRW/TWD prices on narrow phones) so labels never overlap. */
  /* 라벨 4개를 실제 가격 위치(anchor) 순서로 좌→우 배치한다. 현재가가 지지 참고대보다 낮은 종목에서도
     핀과 라벨 순서가 어긋나지 않고, 좁은 모바일 폭에서는 글자 크기를 줄여 절대 겹치지 않게 한다. */
  function placeRangeLabels(order, W, gap) {
    var n = order.length, i, out = [], want = [];
    for (i = 0; i < n; i++) {
      var it = order[i];
      if (it.al === 'left') want[i] = 0;
      else if (it.al === 'right') want[i] = W - it.w;
      else want[i] = it.a * W - it.w / 2;
      want[i] = Math.max(0, Math.min(W - it.w, want[i]));
    }
    /* 왼쪽 → 오른쪽: 왼쪽 이웃과 부딪히면 오른쪽으로 민다 (왼쪽 고정 라벨은 0에 고정) */
    for (i = 0; i < n; i++) {
      if (order[i].al === 'left') out[i] = 0;
      else out[i] = (i === 0) ? want[i] : Math.max(want[i], out[i - 1] + order[i - 1].w + gap);
    }
    /* 오른쪽 → 왼쪽: 오른쪽 이웃과 부딪히면 왼쪽으로 당긴다 (오른쪽 고정 라벨은 오른쪽 끝에 고정) */
    for (i = n - 1; i >= 0; i--) {
      if (order[i].al === 'right') out[i] = W - order[i].w;
      else if (i < n - 1) out[i] = Math.min(out[i], out[i + 1] - order[i].w - gap);
    }
    /* 가장 왼쪽 라벨이 화면 밖이면 전체를 오른쪽으로, 오른쪽 라벨이 넘치면 왼쪽으로 민다 (가운데 정렬 라벨 포함) */
    if (out[0] < 0) {
      var sh0 = -out[0];
      for (i = 0; i < n; i++) out[i] += sh0;
    }
    if (out[n - 1] + order[n - 1].w > W) {
      var sh1 = out[n - 1] + order[n - 1].w - W;
      for (i = 0; i < n; i++) out[i] -= sh1;
    }
    /* now 라벨이 핀보다 오른쪽으로 밀렸으면 왼쪽 이웃 라벨들과 함께 최대한 왼쪽으로 당겨 핀 위로 되돌린다 */
    var iNow = -1;
    for (i = 0; i < n; i++) if (order[i].role === 'now') { iNow = i; break; }
    if (iNow > 0) {
      var need = out[iNow] - want[iNow];
      if (need > 0.3) {
        var lo = iNow - 1;
        while (lo >= 0 && order[lo].al !== 'left') lo--;
        lo += 1;
        if (lo < iNow) {
          var leftEdge = lo === 0 ? 0 : (out[lo - 1] + order[lo - 1].w + gap);
          var slack = out[lo] - leftEdge;
          var shift = Math.min(need, Math.max(0, slack));
          if (shift > 0.3) for (var q = lo; q <= iNow; q++) out[q] -= shift;
        }
      }
    }
    return out;
  }
  function layoutRangeBar(bar) {
    if (!bar || !bar.classList) return true;
    var wrap = bar.querySelector('.rb-labels');
    if (!wrap) return true;
    var W = wrap.clientWidth;
    if (!W) return false;
    var els = Array.prototype.slice.call(wrap.querySelectorAll('.rb-lab'));
    if (els.length < 2) return true;
    var cs = window.getComputedStyle ? window.getComputedStyle(bar) : null;
    var u = cs ? (parseFloat(cs.getPropertyValue('--u')) || 1) : 1;
    var gap = Math.max(3, 5 * u);
    function measure() {
      return els.map(function (e, i) {
        var r = e.getBoundingClientRect();
        return { el: e, role: e.getAttribute('data-role') || '', a: parseFloat(e.getAttribute('data-anchor')) || 0,
          al: e.getAttribute('data-align') || 'center', w: r.width, i: i };
      });
    }
    if (bar.getAttribute('data-rb-fit')) { bar.removeAttribute('data-rb-fit'); bar.style.setProperty('--rb-f', '1'); }
    var fit = 1, items, order, out, ok = false;
    for (var round = 0; round < 8; round++) {
      items = measure();
      var sumW = 0;
      for (var s = 0; s < items.length; s++) sumW += items[s].w;
      var usable = W - gap * (items.length - 1) - 2 * (items.length - 1);
      if (sumW > usable + 0.5 && fit > 0.5) {
        fit = Math.max(0.5, fit * (usable / sumW) * 0.985);
        bar.style.setProperty('--rb-f', fit.toFixed(3));
        bar.setAttribute('data-rb-fit', fit.toFixed(3));
        continue;
      }
      order = items.slice().sort(function (x, y) { return x.a - y.a || x.i - y.i; });
      out = placeRangeLabels(order, W, gap);
      ok = true;
      for (var v = 0; v < order.length; v++) {
        if (out[v] < -0.5 || out[v] + order[v].w > W + 0.5) ok = false;
        if (v > 0 && out[v] < out[v - 1] + order[v - 1].w + gap - 0.5) ok = false;
      }
      if (ok) break;
      if (fit <= 0.5) break;
      fit = Math.max(0.5, fit * 0.96);
      bar.style.setProperty('--rb-f', fit.toFixed(3));
      bar.setAttribute('data-rb-fit', fit.toFixed(3));
    }
    for (var n = 0; n < order.length; n++) order[n].el.style.left = out[n].toFixed(1) + 'px';
    /* 트랙 위 현재가 알약 — 알약 왼쪽 20% 지점이 NOW 핀 바로 위에 오도록(왼쪽에서 18u) 놓고,
       좌우로 넘칠 때만 클램프한다 (오른쪽 끝은 W - cw, 왼쪽 끝은 0). */
    var cap = bar.querySelector('.rb-nowcap');
    if (cap) {
      var cw = cap.getBoundingClientRect().width;
      var ca = parseFloat(cap.getAttribute('data-anchor')) || 0;
      var stg = bar.querySelector('.rb-stage');
      var sw = stg && stg.clientWidth ? stg.clientWidth : W;
      var cx = ca * sw - 18 * u;
      cx = Math.max(0, Math.min(sw - cw, cx));
      cap.style.left = cx.toFixed(1) + 'px';
      cap.style.transform = 'none';
    }
    bar.classList.add('rb-ready');
    return true;
  }
  function layoutRangeBars() {
    var list = document.querySelectorAll('.rangebar[data-rb]');
    for (var i = 0; i < list.length; i++) if (!layoutRangeBar(list[i])) scheduleRangeBarLayout(list[i]);
  }
  function scheduleRangeBarLayout(bar) {
    if (bar.getAttribute('data-rb-q') === '1') return;
    var tries = parseInt(bar.getAttribute('data-rb-wait') || '0', 10) || 0;
    if (tries >= 10) return;
    bar.setAttribute('data-rb-q', '1');
    bar.setAttribute('data-rb-wait', String(tries + 1));
    window.requestAnimationFrame(function () {
      bar.removeAttribute('data-rb-q');
      if (!layoutRangeBar(bar)) scheduleRangeBarLayout(bar);
    });
  }
  window.addEventListener('resize', function () { layoutRangeBars(); });
  if (document.fonts && document.fonts.ready && document.fonts.ready.then) document.fonts.ready.then(function () { layoutRangeBars(); });
  /* ---------- language packs — EN is baked into the HTML; other languages load from the page's JSON pack on switch ---------- */
  var i18nPack = null, i18nLoading = null, i18nOrig = {};
  function i18nSrc() { var m = document.querySelector('meta[name="st-i18n"]'); return m ? m.getAttribute('content') : null; }
  function applyI18nPack() {
    if (!i18nPack) return;
    var l = norm(document.documentElement.lang || 'en');
    var els = document.querySelectorAll('[data-i18n]');
    for (var i = 0; i < els.length; i++) {
      var el = els[i], id = el.getAttribute('data-i18n');
      if (!(id in i18nOrig)) i18nOrig[id] = el.innerHTML;
      var row = i18nPack[id];
      var v = row ? row[l] : null;
      el.innerHTML = (v != null) ? v : i18nOrig[id];
      if (el.getAttribute('data-i18n-only') === '1') el.style.display = (v != null) ? (el.classList && el.classList.contains('g-note') ? 'block' : '') : 'none';
    }
    if (i18nPack.__title) {
      var tb = i18nPack.__title[l] || i18nPack.__title.en;
      if (tb) document.title = (l === 'zh' && hantOn) ? toHant(tb) : tb;
    }
    if (i18nPack.__desc) {
      var db = i18nPack.__desc[l] || i18nPack.__desc.en;
      var md = document.querySelector('meta[name="description"]');
      if (md && db) {
        md.setAttribute('content', (l === 'zh' && hantOn) ? toHant(db) : db);
        var ogd = document.querySelector('meta[property="og:description"]'); if (ogd) ogd.setAttribute('content', db);
      }
    }
    textNodes = null;
    applyHant();
    syncLocalLinks(l, hantOn);
    layoutRangeBars();
  }
  function loadI18nPack() {
    if (i18nPack) { applyI18nPack(); return; }
    var src = i18nSrc();
    if (!src) return;
    if (!i18nLoading) {
      i18nLoading = fetch(src).then(function (r) { return r.ok ? r.json() : {}; }).then(function (d) { i18nPack = d || {}; }).catch(function () { i18nPack = {}; });
    }
    i18nLoading.then(function () { if (i18nPack && Object.keys(i18nPack).length) applyI18nPack(); });
  }
  /* 언어 ▾ 드롭다운(JA·ZH·繁·ID) — 현재 언어가 안에 있으면 ▾ 버튼에 코드(JA 등)를 표시하고 닫는다 */
  function syncLangMore(l) {
    var mores = document.querySelectorAll('.lang-switch .lang-more');
    for (var i = 0; i < mores.length; i++) {
      var hit = null, bs = mores[i].querySelectorAll('[data-set-lang]');
      for (var j = 0; j < bs.length; j++) { if (bs[j].getAttribute('data-set-lang') === l) hit = l; }
      if (hit) {
        mores[i].classList.add('active');
        var c = mores[i].querySelector('.lm-code');
        if (c) c.textContent = hit.toUpperCase();
      } else { mores[i].classList.remove('active'); }
      mores[i].removeAttribute('open');
    }
  }
  function setLang(lang, hantParam, persist) {
    var l = norm(String(lang || '').toLowerCase());
    document.documentElement.lang = l;
    if (hantParam === '1' || hantParam === '0') { hantPref = hantParam; try { localStorage.setItem(HANT_KEY, hantParam); } catch (e) {} }
    hantOn = resolveHant(l, hantParam);
    var cl = contentLang(l);
    var tt = document.querySelector('title[data-ko]');
    var baseTitle = tt ? (cl === 'en' ? tt.getAttribute('data-en') : (tt.getAttribute('data-' + cl) || tt.getAttribute('data-ko'))) : '';
    if (tt) document.title = (cl === 'zh' && hantOn) ? toHant(baseTitle) : baseTitle;
    var md = document.querySelector('meta[name="description"][data-ko]');
    if (md) {
      var baseDesc = cl === 'en' ? md.getAttribute('data-en') : (md.getAttribute('data-' + cl) || md.getAttribute('data-ko'));
      md.setAttribute('content', (cl === 'zh' && hantOn) ? toHant(baseDesc) : baseDesc);
    }
    loadI18nPack();
    var btns = document.querySelectorAll('[data-set-lang]');
    for (var i = 0; i < btns.length; i++) {
      btns[i].setAttribute('aria-pressed', btns[i].getAttribute('data-set-lang') === l ? 'true' : 'false');
    }
    syncLangMore(l);
    syncAppLinks(l, hantOn);
    syncLocalLinks(l, hantOn);
    syncAriaLabels();
    showNote(l);
    applyHant();
    layoutRangeBars();
    var hb = document.querySelectorAll('[data-set-hant]');
    for (var j = 0; j < hb.length; j++) hb[j].setAttribute('aria-pressed', hantOn ? 'true' : 'false');
    /* Only an explicit language-button choice is saved — initial load / ?lang= / browser detection never writes stg_lang. */
    if (persist) { try { localStorage.setItem(KEY, l); localStorage.removeItem(LEGACY_KEY); } catch (e) {} }
    syncThemeUi();
  }
  var initial = null, qHant = null;
  try {
    var sp = new URLSearchParams(location.search || '');
    var ql = (sp.get('lang') || '').toLowerCase();
    if (LANGS.indexOf(ql) >= 0) initial = ql;
    var qh = sp.get('hant');
    if (qh === '1' || qh === '0') qHant = qh;
  } catch (e) {}
  if (qHant) { hantPref = qHant; try { localStorage.setItem(HANT_KEY, qHant); } catch (e) {} }
  /* Global default: English. Browser language (e.g. Korean) never auto-switches the first visit — KO/JA/ZH/ID are one click away. */
  var detected = detectBrowserLocale();
  autoHant = false;
  if (!initial) { try { initial = localStorage.getItem(KEY) || localStorage.getItem(LEGACY_KEY); } catch (e) {} }
  if (!initial) initial = 'en';
  initial = norm(initial);
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { setLang(initial, qHant, false); });
  else setLang(initial, qHant, false);
  document.addEventListener('click', function (e) {
    var b = e.target.closest ? e.target.closest('[data-set-lang]') : null;
    if (b) { e.preventDefault(); setLang(b.getAttribute('data-set-lang'), undefined, true); return; }
    var h = e.target.closest ? e.target.closest('[data-set-hant]') : null;
    if (h) {
      e.preventDefault();
      if (norm(document.documentElement.lang || 'en') !== 'zh') setLang('zh', undefined, true);
      setHant(!hantOn, true);
    }
  });

  /* ---------- theme toggle (☀️ / 🌙 · shared localStorage 'stg_theme' with the ETF site) ---------- */
  function curTheme() { return document.documentElement.getAttribute('data-theme') === 'light' ? 'light' : 'dark'; }
  function syncThemeUi() {
    var t0 = curTheme();
    var ico = t0 === 'dark' ? '☀️' : '🌙';
    var cur = norm(document.documentElement.lang || 'en');
    var lab = cur === 'ko' ? (t0 === 'dark' ? '라이트 테마로 전환' : '다크 테마로 전환') : (t0 === 'dark' ? 'Switch to light theme' : 'Switch to dark theme');
    var bs = document.querySelectorAll('[data-theme-toggle]');
    for (var i = 0; i < bs.length; i++) {
      bs[i].innerHTML = '<span class="tt-ico" aria-hidden="true">' + ico + '</span>';
      bs[i].setAttribute('aria-label', lab); bs[i].setAttribute('title', lab);
    }
    try { var mc = document.querySelector('meta[name="theme-color"]'); if (mc) mc.setAttribute('content', t0 === 'light' ? '#F5F2EB' : '#090A0D'); } catch (e) {}
  }
  function applyTheme(th, persist) {
    th = th === 'light' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', th);
    if (persist) { try { localStorage.setItem('stg_theme', th); } catch (e) {} }
    syncThemeUi();
    try { document.dispatchEvent(new CustomEvent('stg-theme', { detail: th })); } catch (e) {}
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest ? e.target.closest('[data-theme-toggle]') : null;
    if (b) { applyTheme(curTheme() === 'dark' ? 'light' : 'dark', true); return; }
  });
  /* More ▾ · 언어 ▾ 드롭다운 — 바깥 클릭 시 닫기 (열기/닫기는 <details> 기본 동작) */
  document.addEventListener('click', function (e) {
    var open = document.querySelectorAll('.nav-more[open], .lang-more[open]');
    if (!open.length) return;
    if (e.target.closest && e.target.closest('.nav-more, .lang-more')) return;
    for (var i = 0; i < open.length; i++) open[i].removeAttribute('open');
  });
  /* 언어 ▾ 드롭다운 — ESC 닫기 */
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape' && e.key !== 'Esc') return;
    var open = document.querySelectorAll('.lang-more[open]');
    for (var i = 0; i < open.length; i++) {
      open[i].removeAttribute('open');
      var s = open[i].querySelector('summary');
      if (s) { try { s.focus(); } catch (err) {} }
    }
  });
  syncThemeUi();
})();
