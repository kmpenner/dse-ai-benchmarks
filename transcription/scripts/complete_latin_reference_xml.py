# -*- coding: utf-8 -*-
import xml.etree.ElementTree as ET

reference_xml = '''<?xml version="1.0" encoding="UTF-8"?>
<?xml-model href="https://epidoc.stoa.org/schema/9.5/tei-epidoc.rng" schematypens="http://relaxng.org/ns/structure/1.0"?>
<TEI xmlns="http://www.tei-c.org/ns/1.0">
    <teiHeader>
        <fileDesc>
            <titleStmt>
                <title type="document" n="Vat_lat_629_f3v_reference">Reference Transcriptions — Vat.lat.629, Folio 3v</title>
                <author>Isidore of Seville</author>
                <editor role="transcriber">Demarquis Moss</editor>
            </titleStmt>
            <publicationStmt>
                <publisher>
                    <name type="org">St. Francis Xavier University</name>
                </publisher>
                <availability>
                    <p>(C) 2026 St. Francis Xavier University</p>
                </availability>
            </publicationStmt>
            <sourceDesc>
                <msDesc>
                    <msIdentifier>
                        <repository>Biblioteca Apostolica Vaticana</repository>
                        <idno>Vat.lat.629</idno>
                    </msIdentifier>
                </msDesc>
            </sourceDesc>
        </fileDesc>
    </teiHeader>
    <text xml:lang="lat">
        <body>
            <div type="reference_transcriptions" n="Vat.lat.629_f3v">
                <!-- Section 36: Eliseus (tail) -->
                <div type="textpart" subtype="section" n="36">
                    <head>Eliseus (§36 tail)</head>
                    <div type="edition" subtype="normalized" label="Critical Edition (Chaparro Gómez 1985)">
                        <ab n="36">aurea uitula in Galgalis mugitum dedit, eiusque uox in Hierusalem personauit. Tunc quidam plagus uates praedixit : « Hodie in Hierusalem natus est propheta, qui cuncta eorum destruet et ydolatria ». Hic gemino Heliae glorificatus spiritu, plurimus atque magnus uirtutum signis emicuit. Iordanis transitu suo diuisus ; refrenatis undis retro conuerti aquas ; Iericho sterilem fontem demerse uasculo salis infecunditatem perduxit. Pueros insultantes sibi uerbo tradidit bestiis repente deuorandos. Sanguineas aquas in necem hostium decurrere fecit. Inter haec sterilem conceptioni uerbo fecundauit, eiusque filium mortuum suscitauit. Ciborum temperat amaritudinem. Denique ex decem panibus plebe refecta reliquias collegit. Et Naaman leprae stigmatibus lauacro Iordanis purgauit. Lepra quoque maledicti sparsit discipulum. Ferrum securis in Iordanem mersum, ligno in aquis misso, supernatare fecit ; hostem Syriae caecitate percussit, mortem incredulo praedicauit, fragore quadrigarum fugauit hostem, obsidionem dispersit, famem reppulit. Postremo post mortem exanimo cadaueri uitam dedit ; cuius sepulcrum usque hodie in Sebastia ciuitate ostenditur, honore satis dignum et magna habitum ueneratione.</ab>
                    </div>
                    <div type="edition" subtype="diplomatic" label="Diplomatic Transcription (Vat.lat.629 f. 3v)">
                        <ab n="36">aurea uitula in galgalis. mugitū dedit. euiſq: uox <lb /> in ierlḿ p̄ſonauit. Tunc quidā plaguſ uateſ p̄dix. <lb /> hodie in ierlḿ natuſ ē. p̄pha. qui cuncta eog deſtru <lb break="no" />et et ýdolatria. Hic gemino elie glorificat̄ ſpū. plu <lb break="no" />rimuſ atq: magnus uirtutū ſigniſ emicuit. Iorda <lb break="no" />niſ tranſitu ſuo diuiſuſ: refrenatiſ undiſ retro <lb /> conuerti aquas. Iericho ſterile fontē demerſo <lb /> uaſculo ſaliſ. infecunditatē p̄duxit. Pueros in <lb break="no" />ſultanteſ ſibi. uerbo tradidit beſtiiſ. repente <lb /> deuorandos. Sanguineas aquas in necem ho <lb break="no" />ſtium decurrere fecit. Inter hec ſterilem conce <lb break="no" />ptioni ūb̄o fecundauit. euiſq: filiū mortuum ſu <lb break="no" />ſcitauit. Cibog temperat amaritudinē. Deniq: <lb /> ex decem panib; plebe refecta. reliquias collegit. <lb /> Et naamā lepre ſtigmatib; lauacro iordanis pur <lb break="no" />gauit. Lepra quoq: maledicti ſparſit diſciplin. <lb /> Ferrū ſecuriſ in iordane emerſum. ligno in aquā <lb /> miſſo. ſupnatare fecit. Hoſteſ ſirrie cecitate p̄ <lb break="no" />cuſſit. &amp; mortē incredulo p̄dicauit. Fragore <lb /> quadrigarū fugauit hoſtem. &amp; obſidionē di <lb break="no" />ſpſit. Famem repulit. Poſtremo poſt mortem <lb /> exanimi cadaueri uitā dedit. Cuius ſepulchrū <lb /> uſq: hodie in ſebaſtia ciuitate oſtendit̄. hono <lb break="no" />re ſatiſ dignū et magna habitu ueneratione.</ab>
                    </div>
                </div>

                <!-- Section 37: Esaias -->
                <div type="textpart" subtype="section" n="37">
                    <head>Esaias (§37)</head>
                    <div type="edition" subtype="normalized" label="Critical Edition (Chaparro Gómez 1985)">
                        <ab n="37">1. Esaias filius Amos, non illius prophetae, sed alterius qui simile nuncupatus est nomine : ille enim ex numero pastorum fuit de oppido Thecue, hic genere nobilis ortus in Hierusalem ; quem etiam aiunt Hebraei socerum fuisse Manasse ; in quo tanta fuit sanctitatis et uitae excellentia, ut unam tantum dicatur habuisse tunicam cilicinam, quaque etiam postmodum pro delicto populi abiectam, sacco membra cooperuit ; sed et hoc ad extremum deposito, iuxta imperium Domini nudo corpore nudoque uestigio in conuentu populi conuersatus est ; sicque feruorem aestuum hiemisque pruinas atque imbrium potestates sustinuit, ut Dei praeceptis obediret et populi deploraret delicta. <lb /> 2. Hic decem gradibus recedentem umbram retro ascendere iussit ; huius oraculo rex Ezechias mortis dilationem promeruit ; quem Manasses extensum a uertice per medium secuit atrocique supplicio excruciatum extincxit. <lb /> 3. Tradunt autem Hebraei duabus ex causis interfectum fuisse Esaiam : unum, quod eos appellauerit principes Sodomorum et populum Gomorrae ; alterum, quod, testante Domino ad Moysen « non poteris uidere faciem meam », iste ausus est exclamare : « Vidi Dominum sedentem super thronum excelsum... », non arbitrantes caecati mente Iudaei quod in sequentibus faciem et pedes Dei Seraphin texisse narrauerat ac media tantum eius uidisse scribat. Iacet sub quercu Rogel, iuxta decursus aquarum, quas Ezechias rex Iuda mole constructo terrae exposuerat.</ab>
                    </div>
                    <div type="edition" subtype="diplomatic" label="Diplomatic Transcription (Vat.lat.629 f. 3v)">
                        <ab n="37"><hi rend="rubric">E</hi>Saias filius amos. non illius <lb /> pphe. sed alterius qui simile nuncupat̄ ē no <lb break="no" />mine. Hic enim ex numero pastog fuit. de oppido <lb /> thecue. Hic autē genere nobili ortus ē. ierlḿ. <lb /> Quē etiā hebrei aiunt socrū fuisse manassē. In quo <lb /> tanta fuit scitas. et uitē excellentia. ut unā <lb /> tantū diceret habuisse tunicā cilicinā. Quamq: <lb /> etiam post modū p̄delicto ppĺi abiectam. sacco <lb /> membra cooperuit. Sed et hoc ad extremū depo <lb break="no" />sito. iuxta impium dn̄i nudo corpore. nudoq: <lb /> uestigio in conuentu ppĺi conuersatus ē. Sicq: <lb /> feruorē estuū. hiemisq: pruinas. atq: imbriū <lb /> potestates sustinuit. ut d́i p̄ceptis obediret. &amp; <lb /> ppĺi deploraret delicta. Hic decem gradibus <lb /> recedentē umbrā solis retro ascendē iussit. Hu <lb break="no" />ius oraculū rex ezechias mortis dilationem <lb /> p̄meruit. Quē manasses extensū a uertice p̄ <lb /> medium secuit. atroq: supplicio excruciatum <lb /> extinxit. Tradunt autē ebrei duab; ex causis <lb /> interfectū fuisse esaiam. Vnū qd̄ eos appel <lb break="no" />lauerit principes. &amp; p̄los gomorre. Alterū <lb /> qd̄ testante dn̄o ad moysen. Non poteris uidē <lb /> faciē meam. iste ausus ē exclamare. Vidi <lb /> dn̄m sedentē sup̄ thronū excelsum. Non ar <lb break="no" />bitrantes cecitatē mentis iudei. qd̄ in seqntib; faciē <lb /> &amp; pedes seraphin texisse narrauerat. ac media tantū <lb /> eius uidisse scribat. Iacet sub quercu rogel <lb /> iuxta decursus aquarū. quas ezechias rex iuda mole <lb /> constructo ere exposuerat.</ab>
                    </div>
                </div>

                <!-- Section 38: Hieremias -->
                <div type="textpart" subtype="section" n="38">
                    <head>Hieremias (§38)</head>
                    <div type="edition" subtype="normalized" label="Critical Edition (Chaparro Gómez 1985)">
                        <ab n="38">1. Hieremias, ex tribu sacerdotali, ortus in uico Anathoth, quod tribus milibus ab Hierusalem distat. Sacerdos in Iudaea positus, propheta in gentibus consecratus ; antequam plasmaretur agnitus, antequam procederet sanctificatus et, ut uirgo permaneret, admonitus. Hic praedicare puer coepit arguens populum ob delicta et saepius cohortans ad poenitentiam ; sed plebis perfidae saeuientis crudelitate adficitur saepe atque ligatur, in carcerem etiam mittitur, proicitur in lacum, ad ultimum apud Tainas in Aegyptum a populo lapidatur. <lb /> 2. Sepultus in eo loco ubi Pharao rex Aegypti habitauit. Verumtamen, quia precibus suis, serpentibus ab eo loco fugatis, Aegyptios a noxio aspidum morsu eripuit, insigni eum ueneratione amplissimoque honore idem Aegyptii colunt sepulcrumque eius insigni cultu hactenus uenerantur.</ab>
                    </div>
                    <div type="edition" subtype="diplomatic" label="Diplomatic Transcription (Vat.lat.629 f. 3v)">
                        <ab n="38"><hi rend="rubric">H</hi>Ieremias. ex tribu sacerdotali. ortus in uico a <lb break="no" />nathoth. quē. tribus milib; ab ierlḿ. Sacerdos <lb /> in iudea positus. p̄pha in gentib; consecrat̄. Ante quā <lb /> plasmaret̄ agnitus. antequā p̄cedet̄ sanctificat̄. et <lb /> uirgo p̄maneret amonit̄. Hic p̄dicare puer coepit. <lb /> arguens ppĺm ob delicta. &amp; sepius cohortans ad poe <lb break="no" />nitentiam. Sed plebis p̄fide seuientis crudelitate: <lb /> affligit̄ sepe atq: ligatur. In carcerē etiā mittitur: p̄ <lb break="no" />icitur in lacum. Ad ultimū apud thannas in egipto <lb /> a ppĺo lapidatur. Sepultus in eo loco. ubi pharao rex <lb /> egipti habitauerat. Veruntamen quia p̄cib; suis <lb /> serpentib; ab eo loco fugatis. egiptios anxio aspidū <lb /> morsu eripuit. insigni eum ueneratione amplissimo <lb /> q: honore idem egiptii colunt. Sepulchrūq: eius <lb /> insigni cultu hactenus uenerat̄.</ab>
                    </div>
                </div>

                <!-- Section 39: Ezechihel -->
                <div type="textpart" subtype="section" n="39">
                    <head>Ezechihel (§39)</head>
                    <div type="edition" subtype="normalized" label="Critical Edition (Chaparro Gómez 1985)">
                        <ab n="39">Ezechihel, sacerdos, filius Buzi, genitus in terra Sarira ; in typo Christi filius hominis nuncupatus ; hic captiuus cum Ioachim in Babylonia ductus, ad concaptiuos prophetauit corripiens eorum offensiones et zelo Dei motus cuncta eorum crimina et turpitudines arguens ; quem dux populi Israhel interfecit, pro eo quod seueritate uel auctoritate pontificali corriperetur ab eo ob impietate sacrilegii. Sepultus autem est a populo in agro Maur in sepulcro Sem et arfaxat.</ab>
                    </div>
                    <div type="edition" subtype="diplomatic" label="Diplomatic Transcription (Vat.lat.629 f. 3v)">
                        <ab n="39">Ezechihel. ſacerdos, filiuſ buzi, geniť im ṝa ſa <lb break="no" />rara. intŕ po xpi eti filiuſ hominiſ nuncupatʼ. <lb /> hic captiuuſ cum iachin in babilona ductʼ. conca <lb break="no" />ptuiiſ pphauit. corripiens eog offenſiones. Vze <lb break="no" />lo dimotuſ. cuncta eog crimina turpitudinis ar <lb break="no" />guenſ. Quē dux ppli iſrl in<hi rend="overline">t</hi>fecit. p eo ad ſeueritate <lb /> ut auctoritate pontificali corriperetur abeo ob im <lb break="no" />pietatē ſacrilegii. Sepultuſ ē. autē a ppto in agro <lb /> maurim. in ſepulchro regiſ arfaxath.</ab>
                    </div>
                </div>

                <!-- Section 40: Danihel -->
                <div type="textpart" subtype="section" n="40">
                    <head>Danihel (§40)</head>
                    <div type="edition" subtype="normalized" label="Critical Edition (Chaparro Gómez 1985)">
                        <ab n="40">1. Danihel, de tribu Iuda, genere nobilis, princeps omnium Chaldaeorum, sacerdotum regumque prosapia et florens patriae nobilitate. Hic sub Ioachim rege Iuda post excidium Hierusalem cum tribus pueris admodum puer in Babylone translatus est ; uir gloriosus et aspectu decorus, mente humilis, corpore castus, perfectus in fide, egregius in opere, in uirtute summus, in prodigiis clarus, terribilis in signis, cognitor secretorum caelestium, praescius futurorum, uisionum interpres, qui continuatis ieiuniis et orationis instantia futura praenotescere meruit sacramenta. <lb /> 2. Hic inter cetera uisionum mysteria, his uirtutum gestis atque signis effulsit ; principum sceleratorum senum iudicia reprehendens castitatem feminae reuelauit ; tribus hebdomadis dierum exorans pro populo ieiunauit, simulacrum Bel diuinae aspirationis argumento elisit, draconem Babyloniae numen eiusdem gentis offa pice adipe capillis confecta diuinae mentis instinctu incredibili admiratione dirupit, in lacum missus.</ab>
                    </div>
                    <div type="edition" subtype="diplomatic" label="Diplomatic Transcription (Vat.lat.629 f. 3v)">
                        <ab n="40">Daniel de tribu iuda. genere nobili princeps <lb /> o<hi rend="overline">m</hi>ium chaldeoꝝ. ſacerdotū. regumq: ꝑſapia <lb /> efflorenſ. patrię nobilitatē. hic ſub ioachin rege <lb /> iuda. poſt exciduí ierl<hi rend="overline">m</hi> cū trib; pueris admodú <lb /> puer in babilone tranſlatuſ é. vir głoſus. &amp; aſpe <lb break="no" />ctu decorus. mente humilis. corpore caſtus. ꝑfec <lb break="no" />tuſ in fide egregiuſ in opere. In uirtute ſūm´. in ꝑ <lb break="no" />digiiſ clarus. Terribiliſ in ſigniſ. caeleſtiū cognitor <lb /> ſecretoꝝ. Preſciuſ futuroꝝʼ. uiſionũ interpres. <lb /> Qui continuatiſ ieiuniiſ. et orationib;.ʼ inſtantia. <lb /> futura <hi rend="overline">p</hi>noſcere meruit ſac̃menta. hic inter ceťa <lb /> uiſionū mȓſteria. hiſ uirtirtú portentis atq: in ſi <lb break="no" />gniſ effulſit. Principū ſceleratoꝝ. ſenū iudicia rep <lb break="no" />hendenſʼ. caſtitatē feminé reuelauit. Trib; ebdoma <lb break="no" />tib; dierū. exoranſ ꝑ ꝑpło ieiunauit. Simulacrū <lb /> beliſ diuine- aſpirationiſ argumento eliſit. dra <lb break="no" />conē babiloniæ numen eiuſdē gentiſ. offa. pice. <lb /> adipe- capilliſ confecta diuinæ mentis inſtinctu <lb /> incredibili ammiratione- dirupit. In lacū miſſis</ab>
                    </div>
                </div>
            </div>
        </body>
    </text>
</TEI>'''

root = ET.fromstring(reference_xml.encode("utf-8"))
print("Reference XML is well-formed! Root:", root.tag)

with open("transcription/data/raw_xml/Vat.lat.629_0016_fa_0003v_reference.xml", "w", encoding="utf-8") as f:
    f.write(reference_xml)
print("Successfully wrote transcription/data/raw_xml/Vat.lat.629_0016_fa_0003v_reference.xml")

with open("transcription/XML Transcription/Vat.lat.629_0016_fa_0003v_reference.xml", "w", encoding="utf-8") as f:
    f.write(reference_xml)
print("Successfully wrote transcription/XML Transcription/Vat.lat.629_0016_fa_0003v_reference.xml")
