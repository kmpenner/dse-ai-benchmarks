# -*- coding: utf-8 -*-
import xml.etree.ElementTree as ET

full_xml = '''<?xml version="1.0" encoding="UTF-8"?>
<?xml-model href="https://epidoc.stoa.org/schema/9.5/tei-epidoc.rng" schematypens="http://relaxng.org/ns/structure/1.0"?>
<TEI xmlns="http://www.tei-c.org/ns/1.0">
    <teiHeader>
        <fileDesc>
            <titleStmt>
                <title type="document" n="Vat_lat_629_f3v">Isidore of Seville, De ortu et obitu Patrum — Vat.lat.629, Folio 3v</title>
                <author>Isidore of Seville</author>
                <editor role="transcriber">Demarquis Moss</editor>
            </titleStmt>
            <publicationStmt>
                <publisher>
                    <name type="org">St. Francis Xavier University</name>
                </publisher>
                <availability>
                    <p>(C) 2026 St. Francis Xavier University</p>
                    <p>Licensed under Creative Commons Attribution-ShareAlike 3.0 Unported License.</p>
                </availability>
            </publicationStmt>
            <sourceDesc>
                <msDesc>
                    <msIdentifier>
                        <country>Vatican</country>
                        <settlement>Vatican City</settlement>
                        <repository>Biblioteca Apostolica Vaticana</repository>
                        <idno>Vat.lat.629</idno>
                        <msName xml:lang="la">De ortu et obitu Patrum</msName>
                        <altIdentifier type="digiVatLib">
                            <idno>https://digi.vatlib.it/view/MSS_Vat.lat.629/0016</idno>
                        </altIdentifier>
                    </msIdentifier>
                    <msContents>
                        <msItem>
                            <author>Isidorus Hispalensis</author>
                            <title type="uniform" xml:lang="la">De ortu et obitu Patrum</title>
                            <textLang mainLang="lat">Latin</textLang>
                            <note type="criticalEdition">
                                Critical Edition: César Chaparro Gómez (ed.), Isidoro de Sevilla: De
                                Ortu et Obitu Patrum (Auteurs Latins du Moyen Âge), Paris: Les
                                Belles Lettres, 1985 (Book pp. 163–169 / PDF pp. 166–172; §36–§40).
                            </note>
                        </msItem>
                    </msContents>
                    <physDesc>
                        <objectDesc form="codex">
                            <layoutDesc>
                                <layout columns="2">
                                    <p>Two-column Caroline / Gothic transitional minuscule with rubricated initials.</p>
                                </layout>
                            </layoutDesc>
                        </objectDesc>
                        <handDesc>
                            <p>Written in <term>Caroline / Gothic transitional minuscule</term>.</p>
                        </handDesc>
                    </physDesc>
                    <history>
                        <origin>
                            <origDate notBefore="1000-01-01" notAfter="1199-12-31">11th-12th century</origDate>
                        </origin>
                    </history>
                </msDesc>
            </sourceDesc>
        </fileDesc>
        <profileDesc>
            <langUsage>
                <language ident="lat">Latin</language>
            </langUsage>
        </profileDesc>
    </teiHeader>
    <text xml:lang="lat">
        <body>
            <pb n="3v" facs="Vat.lat.629_0016_fa_0003v.jp2" />
            <div type="edition" subtype="manuscript" n="Vat.lat.629_f3v">
                <!-- Column 1 (Left Column) -->
                <div type="textpart" subtype="column" n="1">
                    <!-- Eliseus (§36 tail) -->
                    <div type="textpart" subtype="section" n="36">
                        <ab n="36">
                        <w lemma="aureus" msd="AFSF">aurea</w>
                        <w lemma="vitula" msd="NFSF">uitula</w>
                        <w lemma="in" msd="P">in</w>
                        <w lemma="Galgal" msd="NDSN">galgalis</w><pc>.</pc>
                        <w lemma="mugitus" msd="NASM"><choice><abbr>mugitū</abbr><expan>mugitum</expan></choice></w>
                        <w lemma="do" msd="VAPI3S">dedit</w><pc>.</pc>
                        <w lemma="is" msd="RP3GSM">euiſ</w><w lemma="que" msd="C"><choice><abbr>q:</abbr><expan>que</expan></choice></w>
                        <w lemma="vox" msd="NFSF">uox</w>
                        <lb />
                        <w lemma="in" msd="P">in</w>
                        <w lemma="Hierusalem" msd="NIDF"><choice><abbr>ierl<hi rend="overline">m</hi></abbr><expan>ierusalem</expan></choice></w>
                        <w lemma="persono" msd="VAPI3S"><choice><abbr><hi rend="overline">p</hi>ſonauit</abbr><expan>personauit</expan></choice></w><pc>.</pc>
                        <w lemma="tunc" msd="D">Tunc</w>
                        <w lemma="quidam" msd="RD-NSM"><choice><abbr>quidā</abbr><expan>quidam</expan></choice></w>
                        <w lemma="plagus" msd="NMSM">plaguſ</w>
                        <w lemma="vates" msd="NMSM">uateſ</w>
                        <w lemma="praedico" msd="VAPI3S"><choice><abbr><hi rend="overline">p</hi>dix</abbr><expan>predixit</expan></choice></w><pc>.</pc>
                        <lb />
                        <w lemma="hodie" msd="D">hodie</w>
                        <w lemma="in" msd="P">in</w>
                        <w lemma="Hierusalem" msd="NIDF"><choice><abbr>ierl<hi rend="overline">m</hi></abbr><expan>ierusalem</expan></choice></w>
                        <w lemma="nascor" msd="VPSP-SNM">natuſ</w>
                        <w lemma="sum" msd="VPAI3S"><choice><abbr>ē</abbr><expan>est</expan></choice></w><pc>.</pc>
                        <w lemma="propheta" msd="NMSM"><choice><abbr><hi rend="overline">p</hi>pha</abbr><expan>propheta</expan></choice></w><pc>.</pc>
                        <w lemma="qui" msd="RR-NSM">qui</w>
                        <w lemma="cunctus" msd="NAPN">cuncta</w>
                        <w lemma="is" msd="RP3GPM"><choice><abbr>eog</abbr><expan>eorum</expan></choice></w>
                        <w lemma="destruo" msd="VFPI3S">deſtru<lb break="no" />et</w>
                        <w lemma="et" msd="C">et</w>
                        <w lemma="idolatria" msd="NAPN">ýdolatria</w><pc>.</pc>
                        <w lemma="hic" msd="RD-NSM">Hic</w>
                        <w lemma="geminus" msd="ADSM">gemino</w>
                        <w lemma="Elias" msd="NGSM">elie</w>
                        <w lemma="glorifico" msd="VPSP-SNM"><choice><abbr>glorificat<hi rend="overline">t</hi></abbr><expan>glorificatus</expan></choice></w>
                        <w lemma="spiritus" msd="NDSM"><choice><abbr>ſp<hi rend="overline">u</hi></abbr><expan>spiritu</expan></choice></w><pc>.</pc>
                        <w lemma="multus" msd="ADSM">plu<lb break="no" />rimuſ</w>
                        <w lemma="atque" msd="C"><choice><abbr>atq:</abbr><expan>atque</expan></choice></w>
                        <w lemma="magnus" msd="ADSM">magnus</w>
                        <w lemma="virtus" msd="NGPF"><choice><abbr>uirtutū</abbr><expan>uirtutum</expan></choice></w>
                        <w lemma="signum" msd="NDPN">ſigniſ</w>
                        <w lemma="emico" msd="VAPI3S">emicuit</w><pc>.</pc>
                        <w lemma="Iordanis" msd="NGSM">Iorda<lb break="no" />niſ</w>
                        <w lemma="transitus" msd="NDSM">tranſitu</w>
                        <w lemma="suus" msd="ADSM">ſuo</w>
                        <w lemma="divido" msd="VPSP-SNM">diuiſuſ</w><pc>:</pc>
                        <w lemma="refreno" msd="VPSP-DPF">refrenatiſ</w>
                        <w lemma="unda" msd="NDPF">undiſ</w>
                        <w lemma="retro" msd="D">retro</w>
                        <lb />
                        <w lemma="converto" msd="VAPF">conuerti</w>
                        <w lemma="aqua" msd="NAPF">aquas</w><pc>.</pc>
                        <w lemma="Iericho" msd="NIDF">Iericho</w>
                        <w lemma="sterilis" msd="ADSM">ſterile</w>
                        <w lemma="fons" msd="NASM"><choice><abbr>fontē</abbr><expan>fontem</expan></choice></w>
                        <w lemma="demergo" msd="VPSP-DSM">demerſo</w>
                        <lb />
                        <w lemma="vasculum" msd="NDSN">uaſculo</w>
                        <w lemma="sal" msd="NGSM">ſaliſ</w><pc>.</pc>
                        <w lemma="infecunditas" msd="NASF"><choice><abbr>infecunditatē</abbr><expan>infecunditatem</expan></choice></w>
                        <w lemma="perduco" msd="VAPI3S"><choice><abbr><hi rend="overline">p</hi>duxit</abbr><expan>perduxit</expan></choice></w><pc>.</pc>
                        <w lemma="puer" msd="NAPM">Pueros</w>
                        <w lemma="insulto" msd="VPAP-APM">in<lb break="no" />ſultanteſ</w>
                        <w lemma="sui" msd="RP3D">ſibi</w><pc>.</pc>
                        <w lemma="verbum" msd="NDSN">uerbo</w>
                        <w lemma="trado" msd="VAPI3S">tradidit</w>
                        <w lemma="bestia" msd="NDPF">beſtiiſ</w><pc>.</pc>
                        <w lemma="repente" msd="D">repente</w>
                        <lb />
                        <w lemma="devoro" msd="VPGP-APM">deuorandos</w><pc>.</pc>
                        <w lemma="sanguineus" msd="AAPF">Sanguineas</w>
                        <w lemma="aqua" msd="NAPF">aquas</w>
                        <w lemma="in" msd="P">in</w><w lemma="nex" msd="NASF">necem</w>
                        <w lemma="hostis" msd="NGPM">ho<lb break="no" />ſtium</w>
                        <w lemma="decurro" msd="VAPF">decurrere</w>
                        <w lemma="facio" msd="VAPI3S">fecit</w><pc>.</pc>
                        <w lemma="inter" msd="P">Inter</w>
                        <w lemma="hic" msd="RD-APN">hec</w>
                        <w lemma="sterilis" msd="AASF">ſterilem</w>
                        <w lemma="conceptio" msd="NDSF">conce<lb break="no" />ptioni</w>
                        <w lemma="verbum" msd="NDSN"><choice><abbr><hi rend="overline">u</hi>b̄o</abbr><expan>uerbo</expan></choice></w>
                        <w lemma="fecundo" msd="VAPI3S">fecundauit</w><pc>.</pc>
                        <w lemma="is" msd="RP3GSM">euiſ</w><w lemma="que" msd="C"><choice><abbr>q:</abbr><expan>que</expan></choice></w>
                        <w lemma="filius" msd="NASM"><choice><abbr>filiū</abbr><expan>filium</expan></choice></w>
                        <w lemma="mortuus" msd="AASM">mortuum</w>
                        <w lemma="suscito" msd="VAPI3S">ſu<lb break="no" />ſcitauit</w><pc>.</pc>
                        <w lemma="cibus" msd="NGPM"><choice><abbr>Cibog</abbr><expan>Ciborum</expan></choice></w>
                        <w lemma="tempero" msd="VPSI3S">temperat</w>
                        <w lemma="amaritudo" msd="NASF"><choice><abbr>amaritudinē</abbr><expan>amaritudinem</expan></choice></w><pc>.</pc>
                        <w lemma="denique" msd="D"><choice><abbr>Deniq:</abbr><expan>Denique</expan></choice></w>
                        <lb />
                        <w lemma="ex" msd="P">ex</w>
                        <w lemma="decem" msd="M">decem</w>
                        <w lemma="panis" msd="NDPM"><choice><abbr>panib;</abbr><expan>panibus</expan></choice></w>
                        <w lemma="plebs" msd="NDSF">plebe</w>
                        <w lemma="reficio" msd="VPSP-DSF">refecta</w><pc>.</pc>
                        <w lemma="reliquia" msd="NAPF">reliquias</w>
                        <w lemma="colligo" msd="VAPI3S">collegit</w><pc>.</pc>
                        <lb />
                        <w lemma="et" msd="C">Et</w>
                        <w lemma="Naaman" msd="NIDF"><choice><abbr>naamā</abbr><expan>naaman</expan></choice></w>
                        <w lemma="lepra" msd="NGSF">lepre</w>
                        <w lemma="stigma" msd="NDPN"><choice><abbr>ſtigmatib;</abbr><expan>stigmatibus</expan></choice></w>
                        <w lemma="lavacrum" msd="NDSN">lauacro</w>
                        <w lemma="Iordanis" msd="NGSM">iordanis</w>
                        <w lemma="purgo" msd="VAPI3S">pur<lb break="no" />gauit</w><pc>.</pc>
                        <w lemma="lepra" msd="NDSF">Lepra</w>
                        <w lemma="quoque" msd="D"><choice><abbr>quoq:</abbr><expan>quoque</expan></choice></w>
                        <w lemma="maledictus" msd="AGSM">maledicti</w>
                        <w lemma="spargo" msd="VAPI3S">ſparſit</w>
                        <w lemma="discipulus" msd="NASM">diſciplin</w><pc>.</pc>
                        <lb />
                        <w lemma="ferrum" msd="NASN"><choice><abbr>Ferrū</abbr><expan>Ferrum</expan></choice></w>
                        <w lemma="securis" msd="NGSF">ſecuriſ</w>
                        <w lemma="in" msd="P">in</w>
                        <w lemma="Iordanis" msd="NDSM">iordane</w>
                        <w lemma="emergo" msd="VPSP-ASN">emerſum</w><pc>.</pc>
                        <w lemma="lignum" msd="NDSN">ligno</w>
                        <w lemma="in" msd="P">in</w>
                        <w lemma="aqua" msd="NASF"><choice><abbr>aquā</abbr><expan>aquam</expan></choice></w>
                        <lb />
                        <w lemma="mitto" msd="VPSP-DSN">miſſo</w><pc>.</pc>
                        <w lemma="supernato" msd="VAPF"><choice><abbr>ſupnatare</abbr><expan>supernatare</expan></choice></w>
                        <w lemma="facio" msd="VAPI3S">fecit</w><pc>.</pc>
                        <w lemma="hostis" msd="NAPM">Hoſteſ</w>
                        <w lemma="Syria" msd="NGSF">ſirrie</w>
                        <w lemma="caecitas" msd="NDSF">cecitate</w>
                        <w lemma="percutio" msd="VAPI3S"><choice><abbr><hi rend="overline">p</hi></abbr><expan>per</expan></choice><lb break="no" />cuſſit</w><pc>.</pc>
                        <w lemma="et" msd="C">&amp;</w>
                        <w lemma="mors" msd="NASF"><choice><abbr>mortē</abbr><expan>mortem</expan></choice></w>
                        <w lemma="incredulus" msd="ADSM">incredulo</w>
                        <w lemma="praedico" msd="VAPI3S"><choice><abbr><hi rend="overline">p</hi>dicauit</abbr><expan>predicauit</expan></choice></w><pc>.</pc>
                        <w lemma="fragor" msd="NDSM">Fragore</w>
                        <lb />
                        <w lemma="quadriga" msd="NGPF"><choice><abbr>quadrigarū</abbr><expan>quadrigarum</expan></choice></w>
                        <w lemma="fugo" msd="VAPI3S">fugauit</w>
                        <w lemma="hostis" msd="NASM">hoſtem</w><pc>.</pc>
                        <w lemma="et" msd="C">&amp;</w>
                        <w lemma="obsidio" msd="NASF"><choice><abbr>obſidionē</abbr><expan>obsidionem</expan></choice></w>
                        <w lemma="dispergo" msd="VAPI3S"><choice><abbr>di<lb break="no" />ſpſit</abbr><expan>dispersit</expan></choice></w><pc>.</pc>
                        <w lemma="fames" msd="NASF">Famem</w>
                        <w lemma="repello" msd="VAPI3S">repulit</w><pc>.</pc>
                        <w lemma="postremo" msd="D">Poſtremo</w>
                        <w lemma="post" msd="P">poſt</w>
                        <w lemma="mors" msd="NASF">mortem</w>
                        <lb />
                        <w lemma="exanimus" msd="ADSN">exanimi</w>
                        <w lemma="cadaver" msd="NDSN">cadaueri</w>
                        <w lemma="vita" msd="NASF"><choice><abbr>uitā</abbr><expan>uitam</expan></choice></w>
                        <w lemma="do" msd="VAPI3S">dedit</w><pc>.</pc>
                        <w lemma="qui" msd="RR-GSN">Cuius</w>
                        <w lemma="sepulcrum" msd="NASN"><choice><abbr>ſepulchrū</abbr><expan>sepulchrum</expan></choice></w>
                        <lb />
                        <w lemma="usque" msd="D"><choice><abbr>uſq:</abbr><expan>usque</expan></choice></w>
                        <w lemma="hodie" msd="D">hodie</w>
                        <w lemma="in" msd="P">in</w><w lemma="Sebastia" msd="NDSF">ſebaſtia</w>
                        <w lemma="civitas" msd="NDSF">ciuitate</w>
                        <w lemma="ostendo" msd="VPSI3S"><choice><abbr>oſtendit<hi rend="overline">t</hi></abbr><expan>ostenditur</expan></choice></w><pc>.</pc>
                        <w lemma="honor" msd="NDSM">hono<lb break="no" />re</w>
                        <w lemma="satis" msd="D">ſatiſ</w>
                        <w lemma="dignus" msd="AASN"><choice><abbr>dignū</abbr><expan>dignum</expan></choice></w>
                        <w lemma="et" msd="C">et</w>
                        <w lemma="magnus" msd="ADSF">magna</w>
                        <w lemma="habeo" msd="VPSP-ASN">habitu</w>
                        <w lemma="veneratio" msd="NDSF">ueneratione</w><pc>.</pc>
                        </ab>
                    </div>
                    <!-- Esaias (§37) -->
                    <div type="textpart" subtype="section" n="37">
                        <head type="rubric">
                            <hi rend="rubric">E</hi>
                        </head>
                        <ab n="37">
                        <w lemma="Esaias" msd="NMSM">Saias</w>
                        <w lemma="filius" msd="NMSM">filius</w>
                        <w lemma="Amos" msd="NGSM">amos</w><pc>.</pc>
                        <w lemma="non" msd="D">non</w>
                        <w lemma="ille" msd="RD-GSM">illius</w>
                        <lb />
                        <w lemma="propheta" msd="NGSM"><choice><abbr>pphe</abbr><expan>prophete</expan></choice></w><pc>.</pc>
                        <w lemma="sed" msd="C">sed</w>
                        <w lemma="alter" msd="RD-GSM">alterius</w>
                        <w lemma="qui" msd="RR-NSM">qui</w>
                        <w lemma="similiter" msd="D">simile</w>
                        <w lemma="nuncupo" msd="VPSP-SNM"><choice><abbr>nuncupat<hi rend="overline">t</hi></abbr><expan>nuncupatus</expan></choice></w>
                        <w lemma="sum" msd="VPAI3S"><choice><abbr>ē</abbr><expan>est</expan></choice></w>
                        <w lemma="nomen" msd="NDSN">no<lb break="no" />mine</w><pc>.</pc>
                        <w lemma="hic" msd="RD-NSM">Hic</w>
                        <w lemma="enim" msd="C">enim</w>
                        <w lemma="ex" msd="P">ex</w>
                        <w lemma="numerus" msd="NDSM">numero</w>
                        <w lemma="pastor" msd="NGPM"><choice><abbr>pastog</abbr><expan>pastorum</expan></choice></w>
                        <w lemma="sum" msd="VAPI3S">fuit</w><pc>.</pc>
                        <w lemma="de" msd="P">de</w>
                        <w lemma="oppidum" msd="NDSN">oppido</w>
                        <lb />
                        <w lemma="Thecue" msd="NIDF">thecue</w><pc>.</pc>
                        <w lemma="hic" msd="RD-NSM">Hic</w>
                        <w lemma="autem" msd="C"><choice><abbr>autē</abbr><expan>autem</expan></choice></w>
                        <w lemma="genus" msd="NDSN">genere</w>
                        <w lemma="nobilis" msd="ADSM">nobili</w>
                        <w lemma="orior" msd="VPSP-SNM">ortus</w>
                        <w lemma="sum" msd="VPAI3S"><choice><abbr>ē</abbr><expan>est</expan></choice></w><pc>.</pc>
                        <w lemma="Hierusalem" msd="NIDF"><choice><abbr>ierl<hi rend="overline">m</hi></abbr><expan>ierusalem</expan></choice></w><pc>.</pc>
                        <lb />
                        <w lemma="qui" msd="RR-ASM"><choice><abbr>Quē</abbr><expan>Quem</expan></choice></w>
                        <w lemma="etiam" msd="D"><choice><abbr>etiā</abbr><expan>etiam</expan></choice></w>
                        <w lemma="Hebraeus" msd="NMPM">hebrei</w>
                        <w lemma="aio" msd="VPAI3P">aiunt</w>
                        <w lemma="socer" msd="NASM"><choice><abbr>socrū</abbr><expan>socrum</expan></choice></w>
                        <w lemma="sum" msd="VAPF">fuisse</w>
                        <w lemma="Manasses" msd="NGSM"><choice><abbr>manassē</abbr><expan>manassem</expan></choice></w><pc>.</pc>
                        <w lemma="in" msd="P">In</w>
                        <w lemma="qui" msd="RR-NSM">quo</w>
                        <lb />
                        <w lemma="tantus" msd="AFSF">tanta</w>
                        <w lemma="sum" msd="VAPI3S">fuit</w>
                        <w lemma="sanctitas" msd="NGSF"><choice><abbr>scitas</abbr><expan>sanctitas</expan></choice></w><pc>.</pc>
                        <w lemma="et" msd="C">et</w>
                        <w lemma="vita" msd="NGSF">uitē</w>
                        <w lemma="excellentia" msd="NFSF">excellentia</w><pc>.</pc>
                        <w lemma="ut" msd="C">ut</w>
                        <w lemma="unus" msd="AASF"><choice><abbr>unā</abbr><expan>unam</expan></choice></w>
                        <lb />
                        <w lemma="tantum" msd="D"><choice><abbr>tantū</abbr><expan>tantum</expan></choice></w>
                        <w lemma="dico" msd="VPSI3S">diceret</w>
                        <w lemma="habeo" msd="VAPF">habuisse</w>
                        <w lemma="tunica" msd="NASF"><choice><abbr>tunicā</abbr><expan>tunicam</expan></choice></w>
                        <w lemma="cilicinus" msd="AASF"><choice><abbr>cilicinā</abbr><expan>cilicinam</expan></choice></w><pc>.</pc>
                        <w lemma="qui" msd="RR-ASF"><choice><abbr>Quamq:</abbr><expan>Quamque</expan></choice></w>
                        <lb />
                        <w lemma="etiam" msd="D">etiam</w>
                        <w lemma="postmodum" msd="D"><choice><abbr>post modū</abbr><expan>postmodum</expan></choice></w>
                        <w lemma="pro" msd="P"><choice><abbr><hi rend="overline">p</hi></abbr><expan>pro</expan></choice></w><w lemma="delictum" msd="NDSN">delicto</w>
                        <w lemma="populus" msd="NGSM"><choice><abbr>ppl<hi rend="overline">i</hi></abbr><expan>populi</expan></choice></w>
                        <w lemma="abicio" msd="VPSP-ASF">abiectam</w><pc>.</pc>
                        <w lemma="saccus" msd="NDSM">sacco</w>
                        <lb />
                        <w lemma="membrum" msd="NAPN">membra</w>
                        <w lemma="cooperio" msd="VAPI3S">cooperuit</w><pc>.</pc>
                        <w lemma="sed" msd="C">Sed</w>
                        <w lemma="et" msd="C">et</w>
                        <w lemma="hic" msd="RD-ASN">hoc</w>
                        <w lemma="ad" msd="P">ad</w>
                        <w lemma="extremus" msd="AASN"><choice><abbr>extremū</abbr><expan>extremum</expan></choice></w>
                        <w lemma="depono" msd="VPSP-DSN">depo<lb break="no" />sito</w><pc>.</pc>
                        <w lemma="iuxta" msd="P">iuxta</w>
                        <w lemma="imperium" msd="NASN"><choice><abbr>impium</abbr><expan>imperium</expan></choice></w>
                        <w lemma="Dominus" msd="NGSM"><choice><abbr>dn̄i</abbr><expan>domini</expan></choice></w>
                        <w lemma="nudus" msd="ADSN">nudo</w>
                        <w lemma="corpus" msd="NDSN">corpore</w><pc>.</pc>
                        <w lemma="nudus" msd="ADSN">nudo</w><w lemma="que" msd="C"><choice><abbr>q:</abbr><expan>que</expan></choice></w>
                        <lb />
                        <w lemma="vestigium" msd="NDSN">uestigio</w>
                        <w lemma="in" msd="P">in</w>
                        <w lemma="conventus" msd="NDSM"><choice><abbr>conuentu</abbr><expan>conuentu</expan></choice></w>
                        <w lemma="populus" msd="NGSM"><choice><abbr>ppl<hi rend="overline">i</hi></abbr><expan>populi</expan></choice></w>
                        <w lemma="conversor" msd="VPSP-SNM">conuersatus</w>
                        <w lemma="sum" msd="VPAI3S"><choice><abbr>ē</abbr><expan>est</expan></choice></w><pc>.</pc>
                        <w lemma="sic" msd="D">Sic</w><w lemma="que" msd="C"><choice><abbr>q:</abbr><expan>que</expan></choice></w>
                        <lb />
                        <w lemma="fervor" msd="NASM"><choice><abbr>feruorē</abbr><expan>feruorem</expan></choice></w>
                        <w lemma="aestas" msd="NGPF"><choice><abbr>estuū</abbr><expan>estuum</expan></choice></w><pc>.</pc>
                        <w lemma="hiems" msd="NGSF">hiemis</w><w lemma="que" msd="C"><choice><abbr>q:</abbr><expan>que</expan></choice></w>
                        <w lemma="pruina" msd="NAPF">pruinas</w><pc>.</pc>
                        <w lemma="atque" msd="C"><choice><abbr>atq:</abbr><expan>atque</expan></choice></w>
                        <w lemma="imber" msd="NGPM"><choice><abbr>imbriū</abbr><expan>imbrium</expan></choice></w>
                        <lb />
                        <w lemma="potestas" msd="NAPF">potestates</w>
                        <w lemma="sustineo" msd="VAPI3S">sustinuit</w><pc>.</pc>
                        <w lemma="ut" msd="C">ut</w>
                        <w lemma="Deus" msd="NGSM"><choice><abbr>d<hi rend="overline">i</hi></abbr><expan>dei</expan></choice></w>
                        <w lemma="praeceptum" msd="NDPN"><choice><abbr><hi rend="overline">p</hi>ceptis</abbr><expan>preceptis</expan></choice></w>
                        <w lemma="obedio" msd="VPSI3S">obediret</w><pc>.</pc>
                        <w lemma="et" msd="C">&amp;</w>
                        <lb />
                        <w lemma="populus" msd="NGSM"><choice><abbr>ppl<hi rend="overline">i</hi></abbr><expan>populi</expan></choice></w>
                        <w lemma="deploro" msd="VPSI3S">deploraret</w>
                        <w lemma="delictum" msd="NAPN">delicta</w><pc>.</pc>
                        <w lemma="hic" msd="RD-NSM">Hic</w>
                        <w lemma="decem" msd="M">decem</w>
                        <w lemma="gradus" msd="NDPM">gradibus</w>
                        <lb />
                        <w lemma="recedo" msd="VPAP-ASF"><choice><abbr>recedentē</abbr><expan>recedentem</expan></choice></w>
                        <w lemma="umbra" msd="NASF"><choice><abbr>umbrā</abbr><expan>umbram</expan></choice></w>
                        <w lemma="sol" msd="NGSM">solis</w>
                        <w lemma="retro" msd="D">retro</w>
                        <w lemma="ascendo" msd="VAPF"><choice><abbr>ascendē</abbr><expan>ascendere</expan></choice></w>
                        <w lemma="iubeo" msd="VAPI3S">iussit</w><pc>.</pc>
                        <w lemma="hic" msd="RD-GSM">Hu<lb break="no" />ius</w>
                        <w lemma="oraculum" msd="NDSN"><choice><abbr>oraculū</abbr><expan>oraculum</expan></choice></w>
                        <w lemma="rex" msd="NMSM">rex</w>
                        <w lemma="Ezechias" msd="NMSM">ezechias</w>
                        <w lemma="mors" msd="NGSF">mortis</w>
                        <w lemma="dilatio" msd="NASF"><choice><abbr>dilationem</abbr><expan>dilationem</expan></choice></w>
                        <lb />
                        <w lemma="promereo" msd="VAPI3S"><choice><abbr><hi rend="overline">p</hi>meruit</abbr><expan>promeruit</expan></choice></w><pc>.</pc>
                        <w lemma="qui" msd="RR-ASM"><choice><abbr>Quē</abbr><expan>Quem</expan></choice></w>
                        <w lemma="Manasses" msd="NMSM">manasses</w>
                        <w lemma="extendo" msd="VPSP-ASM"><choice><abbr>extensū</abbr><expan>extensum</expan></choice></w>
                        <w lemma="a" msd="P">a</w>
                        <w lemma="vertex" msd="NDSM">uertice</w>
                        <w lemma="per" msd="P"><choice><abbr><hi rend="overline">p</hi></abbr><expan>per</expan></choice></w>
                        <lb />
                        <w lemma="medius" msd="AASN">medium</w>
                        <w lemma="seco" msd="VAPI3S">secuit</w><pc>.</pc>
                        <w lemma="atrox" msd="ADSN">atro</w><w lemma="que" msd="C"><choice><abbr>q:</abbr><expan>que</expan></choice></w>
                        <w lemma="supplicium" msd="NDSN">supplicio</w>
                        <w lemma="excrucio" msd="VPSP-ASM"><choice><abbr>excruciatum</abbr><expan>excruciatum</expan></choice></w>
                        <lb />
                        <w lemma="extinguo" msd="VAPI3S">extinxit</w><pc>.</pc>
                        <w lemma="trado" msd="VPAI3P">Tradunt</w>
                        <w lemma="autem" msd="C"><choice><abbr>autē</abbr><expan>autem</expan></choice></w>
                        <w lemma="Hebraeus" msd="NMPM">ebrei</w>
                        <w lemma="duo" msd="NDPF"><choice><abbr>duab;</abbr><expan>duabus</expan></choice></w>
                        <w lemma="ex" msd="P">ex</w>
                        <w lemma="causa" msd="NDPF">causis</w>
                        <lb />
                        <w lemma="interficio" msd="VPSP-ASM"><choice><abbr>interfectū</abbr><expan>interfectum</expan></choice></w>
                        <w lemma="sum" msd="VAPF">fuisse</w>
                        <w lemma="Esaias" msd="NASM"><choice><abbr>esaiam</abbr><expan>esaiam</expan></choice></w><pc>.</pc>
                        <w lemma="unus" msd="AASN"><choice><abbr>Vnū</abbr><expan>Unum</expan></choice></w>
                        <w lemma="quod" msd="C"><choice><abbr>qd̄</abbr><expan>quod</expan></choice></w>
                        <w lemma="is" msd="RP3APM">eos</w>
                        <w lemma="appello" msd="VAPS3S">appel<lb break="no" />lauerit</w>
                        <w lemma="princeps" msd="NAPM">principes</w><pc>.</pc>
                        <w lemma="et" msd="C">&amp;</w>
                        <w lemma="populus" msd="NAPM"><choice><abbr><hi rend="overline">p</hi>los</abbr><expan>populos</expan></choice></w>
                        <w lemma="Gomorra" msd="NGSF">gomorre</w><pc>.</pc>
                        <w lemma="alter" msd="RD-ASN"><choice><abbr>Alterū</abbr><expan>Alterum</expan></choice></w>
                        <lb />
                        <w lemma="quod" msd="C"><choice><abbr>qd̄</abbr><expan>quod</expan></choice></w>
                        <w lemma="testor" msd="VPAP-DSN">testante</w>
                        <w lemma="Dominus" msd="NDSM"><choice><abbr>dn̄o</abbr><expan>domino</expan></choice></w>
                        <w lemma="ad" msd="P">ad</w>
                        <w lemma="Moyses" msd="NASM">moysen</w><pc>.</pc>
                        <w lemma="non" msd="D">Non</w>
                        <w lemma="possum" msd="VFPI2S">poteris</w>
                        <w lemma="video" msd="VAPF"><choice><abbr>uidē</abbr><expan>uidere</expan></choice></w>
                        <lb />
                        <w lemma="facies" msd="NASF"><choice><abbr>faciē</abbr><expan>faciem</expan></choice></w>
                        <w lemma="meus" msd="AASF">meam</w><pc>.</pc>
                        <w lemma="iste" msd="RD-NSM">iste</w>
                        <w lemma="audeo" msd="VPSP-SNM">ausus</w>
                        <w lemma="sum" msd="VPAI3S"><choice><abbr>ē</abbr><expan>est</expan></choice></w>
                        <w lemma="exclamo" msd="VAPF">exclamare</w><pc>.</pc>
                        <w lemma="video" msd="VAPI1S">Vidi</w>
                        <lb />
                        <w lemma="Dominus" msd="NASM"><choice><abbr>dn̄m</abbr><expan>dominum</expan></choice></w>
                        <w lemma="sedeo" msd="VPAP-ASM"><choice><abbr>sedentē</abbr><expan>sedentem</expan></choice></w>
                        <w lemma="super" msd="P"><choice><abbr>sup̄</abbr><expan>super</expan></choice></w>
                        <w lemma="thronus" msd="NASM"><choice><abbr>thronū</abbr><expan>thronum</expan></choice></w>
                        <w lemma="excelsus" msd="AASM">excelsum</w><pc>.</pc>
                        <w lemma="non" msd="D">Non</w>
                        <w lemma="arbitror" msd="VPAP-NPM">ar</w></ab>
                    </div>
                </div>
                <!-- Column 2 (Right Column) -->
                <div type="textpart" subtype="column" n="2">
                    <!-- Esaias (§37 conclusion) -->
                    <div type="textpart" subtype="section" n="37">
                        <ab n="37b">
                        <w lemma="arbitror" msd="VPAP-NPM">bitrantes</w>
                        <w lemma="caecitas" msd="NDSF"><choice><abbr>cecitatē</abbr><expan>cecitatem</expan></choice></w>
                        <w lemma="mens" msd="NGSF">mentis</w>
                        <w lemma="Iudaeus" msd="NMPM">iudei</w><pc>.</pc>
                        <w lemma="quod" msd="C"><choice><abbr>qd̄</abbr><expan>quod</expan></choice></w>
                        <w lemma="in" msd="P">in</w>
                        <w lemma="sequens" msd="NDPN"><choice><abbr>seqntib;</abbr><expan>sequentibus</expan></choice></w>
                        <w lemma="facies" msd="NASF"><choice><abbr>faciē</abbr><expan>faciem</expan></choice></w>
                        <lb />
                        <w lemma="et" msd="C">&amp;</w>
                        <w lemma="pes" msd="NAPM">pedes</w>
                        <w lemma="Seraphin" msd="NIDF">seraphin</w>
                        <w lemma="tego" msd="VAPF">texisse</w>
                        <w lemma="narro" msd="VAPI3S">narrauerat</w><pc>.</pc>
                        <w lemma="ac" msd="C">ac</w>
                        <w lemma="medius" msd="NAPN">media</w>
                        <w lemma="tantum" msd="D"><choice><abbr>tantū</abbr><expan>tantum</expan></choice></w>
                        <lb />
                        <w lemma="is" msd="RP3GSM">eius</w>
                        <w lemma="video" msd="VAPF">uidisse</w>
                        <w lemma="scribo" msd="VPSI3S">scribat</w><pc>.</pc>
                        <w lemma="iaceo" msd="VPSI3S">Iacet</w>
                        <w lemma="sub" msd="P">sub</w>
                        <w lemma="quercus" msd="NDSF">quercu</w>
                        <w lemma="Rogel" msd="NIDF">rogel</w>
                        <lb />
                        <w lemma="iuxta" msd="P">iuxta</w>
                        <w lemma="decursus" msd="NAPM">decursus</w>
                        <w lemma="aqua" msd="NGPF"><choice><abbr>aquarū</abbr><expan>aquarum</expan></choice></w><pc>.</pc>
                        <w lemma="qui" msd="RR-APF">quas</w>
                        <w lemma="Ezechias" msd="NMSM">ezechias</w>
                        <w lemma="rex" msd="NMSM">rex</w>
                        <w lemma="Iuda" msd="NGSM">iuda</w>
                        <w lemma="moles" msd="NDSF">mole</w>
                        <lb />
                        <w lemma="construo" msd="VPSP-DSF">constructo</w>
                        <w lemma="terra" msd="NDSF">ere</w>
                        <w lemma="expono" msd="VAPI3S">exposuerat</w><pc>.</pc>
                        </ab>
                    </div>
                    <!-- Hieremias (§38) -->
                    <div type="textpart" subtype="section" n="38">
                        <head type="rubric">
                            <hi rend="rubric">H</hi>
                        </head>
                        <ab n="38">
                        <w lemma="Hieremias" msd="NMSM">Ieremias</w><pc>.</pc>
                        <w lemma="ex" msd="P">ex</w>
                        <w lemma="tribus" msd="NDSF">tribu</w>
                        <w lemma="sacerdotalis" msd="ADSF">sacerdotali</w><pc>.</pc>
                        <w lemma="orior" msd="VPSP-SNM">ortus</w>
                        <w lemma="in" msd="P">in</w><w lemma="vicus" msd="NDSM">uico</w>
                        <w lemma="Anathoth" msd="NIDF">a<lb break="no" />nathoth</w><pc>.</pc>
                        <w lemma="qui" msd="RR-NSN"><choice><abbr>quē</abbr><expan>quod</expan></choice></w><pc>.</pc>
                        <w lemma="tribus" msd="NDPF">tribus</w>
                        <w lemma="mille" msd="NDPN"><choice><abbr>milib;</abbr><expan>milibus</expan></choice></w>
                        <w lemma="ab" msd="P">ab</w>
                        <w lemma="Hierusalem" msd="NIDF"><choice><abbr>ierl<hi rend="overline">m</hi></abbr><expan>ierusalem</expan></choice></w><pc>.</pc>
                        <w lemma="sacerdos" msd="NMSM">Sacerdos</w>
                        <lb />
                        <w lemma="in" msd="P">in</w>
                        <w lemma="Iudaea" msd="NDSF">iudea</w>
                        <w lemma="pono" msd="VPSP-SNM">positus</w><pc>.</pc>
                        <w lemma="propheta" msd="NMSM"><choice><abbr><hi rend="overline">p</hi>pha</abbr><expan>propheta</expan></choice></w>
                        <w lemma="in" msd="P">in</w>
                        <w lemma="gens" msd="NDPF"><choice><abbr>gentib;</abbr><expan>gentibus</expan></choice></w>
                        <w lemma="consecro" msd="VPSP-SNM"><choice><abbr>consecrat<hi rend="overline">t</hi></abbr><expan>consecratus</expan></choice></w><pc>.</pc>
                        <w lemma="antequam" msd="C"><choice><abbr>Ante quā</abbr><expan>Antequam</expan></choice></w>
                        <lb />
                        <w lemma="plasmo" msd="VPSI3S"><choice><abbr>plasmaret<hi rend="overline">t</hi></abbr><expan>plasmaretur</expan></choice></w>
                        <w lemma="agnosco" msd="VPSP-SNM">agnitus</w><pc>.</pc>
                        <w lemma="antequam" msd="C"><choice><abbr>antequā</abbr><expan>antequam</expan></choice></w>
                        <w lemma="procedo" msd="VPSI3S"><choice><abbr><hi rend="overline">p</hi>cedet<hi rend="overline">t</hi></abbr><expan>procederet</expan></choice></w>
                        <w lemma="sanctifico" msd="VPSP-SNM"><choice><abbr>sanctificat<hi rend="overline">t</hi></abbr><expan>sanctificatus</expan></choice></w><pc>.</pc>
                        <w lemma="et" msd="C">&amp;</w>
                        <lb />
                        <w lemma="virgo" msd="NFSF">uirgo</w>
                        <w lemma="permaneo" msd="VPSI3S"><choice><abbr><hi rend="overline">p</hi>maneret</abbr><expan>permaneret</expan></choice></w>
                        <w lemma="admoneo" msd="VPSP-SNM"><choice><abbr>amonit<hi rend="overline">t</hi></abbr><expan>admonitus</expan></choice></w><pc>.</pc>
                        <w lemma="hic" msd="RD-NSM">Hic</w>
                        <w lemma="praedico" msd="VAPF"><choice><abbr><hi rend="overline">p</hi>dicare</abbr><expan>predicare</expan></choice></w>
                        <w lemma="puer" msd="NMSM">puer</w>
                        <w lemma="coepi" msd="VAPI3S">coepit</w><pc>.</pc>
                        <lb />
                        <w lemma="arguo" msd="VPAP-SNM">arguens</w>
                        <w lemma="populus" msd="NASM"><choice><abbr>ppl<hi rend="overline">i</hi>m</abbr><expan>populum</expan></choice></w>
                        <w lemma="ob" msd="P">ob</w>
                        <w lemma="delictum" msd="NAPN">delicta</w><pc>.</pc>
                        <w lemma="et" msd="C">&amp;</w>
                        <w lemma="saepe" msd="D">sepius</w>
                        <w lemma="cohortor" msd="VPAP-SNM">cohortans</w>
                        <w lemma="ad" msd="P">ad</w>
                        <w lemma="poenitentia" msd="NASF">poe<lb break="no" />nitentiam</w><pc>.</pc>
                        <w lemma="sed" msd="C">Sed</w>
                        <w lemma="plebs" msd="NGSF">plebis</w>
                        <w lemma="perfidus" msd="AGSF"><choice><abbr><hi rend="overline">p</hi>fide</abbr><expan>perfide</expan></choice></w>
                        <w lemma="saevio" msd="VPAP-GSF">seuientis</w>
                        <w lemma="crudelitas" msd="NDSF">crudelitate</w><pc>:</pc>
                        <lb />
                        <w lemma="affligo" msd="VPSI3S"><choice><abbr>affligit<hi rend="overline">t</hi></abbr><expan>affligitur</expan></choice></w>
                        <w lemma="saepe" msd="D">sepe</w>
                        <w lemma="atque" msd="C"><choice><abbr>atq:</abbr><expan>atque</expan></choice></w>
                        <w lemma="ligo" msd="VPSI3S">ligatur</w><pc>.</pc>
                        <w lemma="in" msd="P">In</w>
                        <w lemma="carcer" msd="NASM"><choice><abbr>carcerē</abbr><expan>carcerem</expan></choice></w>
                        <w lemma="etiam" msd="D"><choice><abbr>etiā</abbr><expan>etiam</expan></choice></w>
                        <w lemma="mitto" msd="VPSI3S">mittitur</w><pc>:</pc>
                        <w lemma="proicio" msd="VPSI3S"><choice><abbr><hi rend="overline">p</hi></abbr><expan>pro</expan></choice><lb break="no" />icitur</w>
                        <w lemma="in" msd="P">in</w>
                        <w lemma="lacus" msd="NASM">lacum</w><pc>.</pc>
                        <w lemma="ad" msd="P">Ad</w>
                        <w lemma="ultimus" msd="AASN"><choice><abbr>ultimū</abbr><expan>ultimum</expan></choice></w>
                        <w lemma="apud" msd="P">apud</w>
                        <w lemma="Thannas" msd="NIDF">thannas</w>
                        <w lemma="in" msd="P">in</w>
                        <w lemma="Aegyptus" msd="NASF">egipto</w>
                        <lb />
                        <w lemma="a" msd="P">a</w>
                        <w lemma="populus" msd="NDSM"><choice><abbr>ppl<hi rend="overline">o</hi></abbr><expan>populo</expan></choice></w>
                        <w lemma="lapido" msd="VPSI3S">lapidatur</w><pc>.</pc>
                        <w lemma="sepelio" msd="VPSP-SNM">Sepultus</w>
                        <w lemma="in" msd="P">in</w>
                        <w lemma="is" msd="RD-NSM">eo</w>
                        <w lemma="locus" msd="NDSM">loco</w><pc>.</pc>
                        <w lemma="ubi" msd="D">ubi</w>
                        <w lemma="Pharao" msd="NMSM">pharao</w>
                        <w lemma="rex" msd="NMSM">rex</w>
                        <lb />
                        <w lemma="Aegyptus" msd="NGSF">egipti</w>
                        <w lemma="habito" msd="VAPF3S">habitauerat</w><pc>.</pc>
                        <w lemma="verumtamen" msd="C">Veruntamen</w>
                        <w lemma="quia" msd="C">quia</w>
                        <w lemma="prex" msd="NDPF"><choice><abbr><hi rend="overline">p</hi>cib;</abbr><expan>precibus</expan></choice></w>
                        <w lemma="suus" msd="ADPF">suis</w>
                        <lb />
                        <w lemma="serpens" msd="NDPF"><choice><abbr>serpentib;</abbr><expan>serpentibus</expan></choice></w>
                        <w lemma="ab" msd="P">ab</w>
                        <w lemma="is" msd="RD-NSM">eo</w>
                        <w lemma="locus" msd="NDSM">loco</w>
                        <w lemma="fugo" msd="VPSP-DPF">fugatis</w><pc>.</pc>
                        <w lemma="Aegyptius" msd="NAPM">egiptios</w>
                        <w lemma="anxius" msd="ADSM">anxio</w>
                        <w lemma="aspis" msd="NGPF"><choice><abbr>aspidū</abbr><expan>aspidum</expan></choice></w>
                        <lb />
                        <w lemma="morsus" msd="NDSM">morsu</w>
                        <w lemma="eripio" msd="VAPI3S">eripuit</w><pc>.</pc>
                        <w lemma="insignis" msd="ADSF">insigni</w>
                        <w lemma="is" msd="RP3ASM">eum</w>
                        <w lemma="veneratio" msd="NDSF">ueneratione</w>
                        <w lemma="amplus" msd="ADSM">amplissimo</w>
                        <lb />
                        <w lemma="que" msd="C"><choice><abbr>q:</abbr><expan>que</expan></choice></w>
                        <w lemma="honor" msd="NDSM">honore</w>
                        <w lemma="idem" msd="RD-NPM">idem</w>
                        <w lemma="Aegyptius" msd="NMPM">egiptii</w>
                        <w lemma="colo" msd="VPAI3P">colunt</w><pc>.</pc>
                        <w lemma="sepulcrum" msd="NASN"><choice><abbr>Sepulchrū</abbr><expan>Sepulchrum</expan></choice></w><w lemma="que" msd="C"><choice><abbr>q:</abbr><expan>que</expan></choice></w>
                        <w lemma="is" msd="RP3GSM">eius</w>
                        <lb />
                        <w lemma="insignis" msd="ADSM">insigni</w>
                        <w lemma="cultus" msd="NDSM">cultu</w>
                        <w lemma="hactenus" msd="D">hactenus</w>
                        <w lemma="veneror" msd="VPSI3S"><choice><abbr>uenerat<hi rend="overline">t</hi></abbr><expan>ueneratur</expan></choice></w><pc>.</pc>
                        </ab>
                    </div>
                    <!-- Ezechihel (§39) -->
                    <div type="textpart" subtype="section" n="39">
                        <head type="rubric">
                            <hi rend="rubric">EZECHIHEL</hi>
                        </head>
                        <ab n="39">
                        <w lemma="Ezechihel" msd="NMSM">Ezechihel</w><pc>.</pc>
                        <w lemma="sacerdos" msd="NMSM">ſacerdos</w><pc>,</pc>
                        <w lemma="filius" msd="NMSM">filiuſ</w>
                        <w lemma="Buzi" msd="NGSM">buzi</w><pc>,</pc>
                        <w lemma="gigno" msd="VPSP-SNM">geniť</w>
                        <w lemma="in" msd="P">im</w>
                        <w lemma="terra" msd="NDSF">ṝa</w>
                        <w lemma="Sarira" msd="NDSF">ſa<lb break="no" />rara</w><pc>.</pc>
                        <w lemma="inter" msd="P">intŕ</w>
                        <w lemma="typus" msd="NDSM">po</w>
                        <w lemma="Christus" msd="NGSM">xpi</w>
                        <w lemma="eti" msd="C">eti</w>
                        <w lemma="filius" msd="NMSM">filiuſ</w>
                        <w lemma="homo" msd="NGSM">hominiſ</w>
                        <w lemma="nuncupo" msd="VPSP-SNM">nuncupatʼ</w><pc>.</pc>
                        <lb />
                        <w lemma="hic" msd="RD-NSM">hic</w>
                        <w lemma="captivus" msd="NMSM">captiuuſ</w>
                        <w lemma="cum" msd="P">cum</w>
                        <w lemma="Ioachim" msd="NIDF">iachin</w>
                        <w lemma="in" msd="P">in</w>
                        <w lemma="Babylonia" msd="NDSF">babilona</w>
                        <w lemma="duco" msd="VPSP-SNM">ductʼ</w><pc>.</pc>
                        <w lemma="concaptivus" msd="NAPM">conca<lb break="no" />ptuiiſ</w>
                        <w lemma="propheta" msd="VAPI3S">pphauit</w><pc>.</pc>
                        <w lemma="corripio" msd="VPAP-SNM">corripiens</w>
                        <w lemma="is" msd="RP3GPM">eog</w>
                        <w lemma="offensio" msd="NAPF">offenſiones</w><pc>.</pc>
                        <w lemma="zelus" msd="NDSM">Vze<lb break="no" />lo</w>
                        <w lemma="moveo" msd="VPSP-SNM">dimotuſ</w><pc>.</pc>
                        <w lemma="cunctus" msd="NAPN">cuncta</w>
                        <w lemma="is" msd="RP3GPM">eog</w>
                        <w lemma="crimen" msd="NAPN">crimina</w>
                        <w lemma="turpitudo" msd="NGSF">turpitudinis</w>
                        <w lemma="arguo" msd="VPAP-SNM">ar<lb break="no" />guenſ</w><pc>.</pc>
                        <w lemma="qui" msd="RR-ASM">Quē</w>
                        <w lemma="dux" msd="NMSM">dux</w>
                        <w lemma="populus" msd="NGSM">ppli</w>
                        <w lemma="Israel" msd="NIDF">iſrl</w>
                        <w lemma="interficio" msd="VAPI3S">in<hi rend="overline">t</hi>fecit</w><pc>.</pc>
                        <w lemma="pro" msd="P">p</w>
                        <w lemma="is" msd="RP3NDS">eo</w>
                        <w lemma="ad" msd="P">ad</w>
                        <w lemma="severitas" msd="NDSF">ſeueritate</w>
                        <lb />
                        <w lemma="vel" msd="C">ut</w>
                        <w lemma="auctoritas" msd="NDSF">auctoritate</w>
                        <w lemma="pontificalis" msd="NDSF">pontificali</w>
                        <w lemma="corripio" msd="VPSI3S">corriperetur</w>
                        <w lemma="ab" msd="P">abeo</w>
                        <w lemma="ob" msd="P">ob</w>
                        <w lemma="impietas" msd="NDSF">im<lb break="no" />pietatē</w>
                        <w lemma="sacrilegium" msd="NGSN">ſacrilegii</w><pc>.</pc>
                        <w lemma="sepelio" msd="VPSP-SNM">Sepultuſ</w>
                        <w lemma="sum" msd="VPAI3S">ē</w><pc>.</pc>
                        <w lemma="autem" msd="C">autē</w>
                        <w lemma="ab" msd="P">a</w>
                        <w lemma="populus" msd="NDSM">ppto</w>
                        <w lemma="in" msd="P">in</w>
                        <w lemma="ager" msd="NDSM">agro</w>
                        <lb />
                        <w lemma="Maur" msd="NIDF">maurim</w><pc>.</pc>
                        <w lemma="in" msd="P">in</w>
                        <w lemma="sepulcrum" msd="NDSN">ſepulchro</w>
                        <w lemma="rex" msd="NGSM">regiſ</w>
                        <w lemma="Arphaxad" msd="NIDF">arfaxath</w><pc>.</pc>
                        </ab>
                    </div>
                    <!-- Danihel (§40) -->
                    <div type="textpart" subtype="section" n="40">
                        <head type="rubric">
                            <hi rend="rubric">D</hi>
                        </head>
                        <ab n="40">
                        <w lemma="Daniel" msd="NMSM">Daniel</w>
                        <w lemma="de" msd="P">de</w>
                        <w lemma="tribus" msd="NDSF">tribu</w>
                        <w lemma="Iuda" msd="NGSM">iuda</w><pc>.</pc>
                        <w lemma="genus" msd="NDSN">genere</w>
                        <w lemma="nobilis" msd="ADSM">nobili</w>
                        <w lemma="princeps" msd="NMSM">princeps</w>
                        <lb />
                        <w lemma="omnis" msd="AGPM"><choice><abbr>o<hi rend="overline">m</hi>ium</abbr><expan>omnium</expan></choice></w>
                        <w lemma="Chaldaei" msd="NGPM"><choice><abbr>chaldeoꝝ</abbr><expan>chaldeorum</expan></choice></w><pc>.</pc>
                        <w lemma="sacerdos" msd="NGPM"><choice><abbr>ſacerdotū</abbr><expan>sacerdotum</expan></choice></w><pc>.</pc>
                        <w lemma="rex" msd="NGPM">regum</w><w lemma="que" msd="C"><choice><abbr>q:</abbr><expan>que</expan></choice></w>
                        <w lemma="prosapia" msd="NDSF"><choice><abbr>ꝑſapia</abbr><expan>prosapia</expan></choice></w>
                        <lb />
                        <w lemma="effloreo" msd="VPAP-SNM">efflorenſ</w><pc>.</pc>
                        <w lemma="patria" msd="NGSF"><choice><orig>patrię</orig><reg>patriae</reg></choice></w>
                        <w lemma="nobilitas" msd="NASF"><choice><abbr>nobilitatē</abbr><expan>nobilitatem</expan></choice></w><pc>.</pc>
                        <w lemma="hic" msd="RD-NSM">hic</w>
                        <w lemma="sub" msd="P">ſub</w>
                        <w lemma="Ioachim" msd="NIDF">ioachin</w>
                        <w lemma="rex" msd="NDSM">rege</w>
                        <lb />
                        <w lemma="Iuda" msd="NGSM">iuda</w><pc>.</pc>
                        <w lemma="post" msd="P">poſt</w>
                        <w lemma="excidium" msd="NASN"><choice><orig>exciduí</orig><reg>excidium</reg></choice></w>
                        <w lemma="Hierusalem" msd="NIDF"><choice><abbr>ierl<hi rend="overline">m</hi></abbr><expan>ierusalem</expan></choice></w>
                        <w lemma="cum" msd="P"><choice><abbr>cū</abbr><expan>cum</expan></choice></w>
                        <w lemma="tres" msd="M"><choice><abbr>trib;</abbr><expan>tribus</expan></choice></w>
                        <w lemma="puer" msd="NDPM">pueris</w>
                        <w lemma="admodum" msd="D"><choice><orig>admodú</orig><reg>admodum</reg></choice></w>
                        <lb />
                        <w lemma="puer" msd="NMSM">puer</w>
                        <w lemma="in" msd="P">in</w>
                        <w lemma="Babylonia" msd="NDSF"><choice><orig>babilone</orig><reg>Babylone</reg></choice></w>
                        <w lemma="transfero" msd="VPSP-SNM">tranſlatuſ</w>
                        <w lemma="sum" msd="VPAI3S"><choice><orig>é</orig><reg>est</reg></choice></w><pc>.</pc>
                        <w lemma="vir" msd="NMSM">vir</w>
                        <w lemma="gloriosus" msd="ADSM"><choice><abbr>głoſus</abbr><expan>gloriosus</expan></choice></w><pc>.</pc>
                        <w lemma="et" msd="C"><choice><orig>&amp;</orig><reg>et</reg></choice></w>
                        <w lemma="aspectus" msd="NDSM">aſpe<lb break="no" />ctu</w>
                        <w lemma="decorus" msd="ADSM">decorus</w><pc>.</pc>
                        <w lemma="mens" msd="NDSF">mente</w>
                        <w lemma="humilis" msd="ADSM">humilis</w><pc>.</pc>
                        <w lemma="corpus" msd="NDSN">corpore</w>
                        <w lemma="castus" msd="ADSM">caſtus</w><pc>.</pc>
                        <w lemma="perficio" msd="VPSP-SNM"><choice><abbr>ꝑfec<lb break="no" />tuſ</abbr><expan>perfectus</expan></choice></w>
                        <w lemma="in" msd="P">in</w>
                        <w lemma="fides" msd="NDSF">fide</w>
                        <w lemma="egregius" msd="ADSM">egregiuſ</w>
                        <w lemma="in" msd="P">in</w>
                        <w lemma="opus" msd="NDSN">opere</w><pc>.</pc>
                        <w lemma="in" msd="P">In</w>
                        <w lemma="virtus" msd="NDSF">uirtute</w>
                        <w lemma="summus" msd="ADSM"><choice><abbr>ſūm´</abbr><expan>summus</expan></choice></w><pc>.</pc>
                        <w lemma="in" msd="P">in</w>
                        <w lemma="prodigium" msd="NDPN"><choice><abbr>ꝑ<lb break="no" />digiiſ</abbr><expan>prodigiis</expan></choice></w>
                        <w lemma="clarus" msd="ADSM">clarus</w><pc>.</pc>
                        <w lemma="terribilis" msd="ADSM">Terribiliſ</w>
                        <w lemma="in" msd="P">in</w>
                        <w lemma="signum" msd="NDPN">ſigniſ</w><pc>.</pc>
                        <w lemma="caelestis" msd="ADPM"><choice><abbr>caeleſtiū</abbr><expan>caelestium</expan></choice></w>
                        <w lemma="cognitor" msd="NMSM">cognitor</w>
                        <lb />
                        <w lemma="secretum" msd="NGPN"><choice><abbr>ſecretoꝝ</abbr><expan>secretorum</expan></choice></w><pc>.</pc>
                        <w lemma="praescius" msd="ADSM"><choice><orig>Preſciuſ</orig><reg>praescius</reg></choice></w>
                        <w lemma="futurus" msd="AGPN"><choice><abbr>futuroꝝʼ</abbr><expan>futurorum</expan></choice></w><pc>.</pc>
                        <w lemma="visio" msd="NGPF"><choice><abbr>uiſionũ</abbr><expan>uisionum</expan></choice></w>
                        <w lemma="interpres" msd="NMSM">interpres</w><pc>.</pc>
                        <lb />
                        <w lemma="qui" msd="RR-NSM">Qui</w>
                        <w lemma="continuo" msd="VPSP-DPF">continuatiſ</w>
                        <w lemma="ieiunium" msd="NDPN"><choice><orig>ieiuniiſ</orig><reg>ieiuniis</reg></choice></w><pc>.</pc>
                        <w lemma="et" msd="C"><choice><orig>&amp;</orig><reg>et</reg></choice></w>
                        <w lemma="oratio" msd="NDPF"><choice><abbr>orationib;</abbr><expan>orationibus</expan></choice></w>
                        <pc>.</pc><w lemma="quidam" msd="D">ʼ</w>
                        <w lemma="instantia" msd="NDSF">inſtantia</w><pc>.</pc>
                        <lb />
                        <w lemma="futurus" msd="AAPN">futura</w>
                        <w lemma="praenosco" msd="VAPF"><choice><abbr><hi rend="overline">p</hi>noſcere</abbr><expan>praenoscere</expan></choice></w>
                        <w lemma="mereor" msd="VAPI3S">meruit</w>
                        <w lemma="sacramentum" msd="NAPN"><choice><abbr>ſac̃menta</abbr><expan>sacramenta</expan></choice></w><pc>.</pc>
                        <w lemma="hic" msd="RD-NSM">hic</w>
                        <w lemma="inter" msd="P">inter</w>
                        <w lemma="ceterus" msd="AAPN"><choice><abbr>ceťa</abbr><expan>cetera</expan></choice></w>
                        <lb />
                        <w lemma="visio" msd="NGPF"><choice><abbr>uiſionū</abbr><expan>uisionum</expan></choice></w>
                        <w lemma="mysterium" msd="NAPN"><choice><abbr>mȓſteria</abbr><expan>mysteria</expan></choice></w><pc>.</pc>
                        <w lemma="hic" msd="RD-DPN">hiſ</w>
                        <w lemma="virtus" msd="NDPF">uirtirtú</w>
                        <w lemma="portentum" msd="NDPN">portentis</w>
                        <w lemma="atque" msd="C"><choice><abbr>atq:</abbr><expan>atque</expan></choice></w>
                        <w lemma="in" msd="P">in</w>
                        <w lemma="signum" msd="NDPN">ſi<lb break="no" />gniſ</w>
                        <w lemma="effulgeo" msd="VAPI3S">effulſit</w><pc>.</pc>
                        <w lemma="princeps" msd="NGPM"><choice><abbr>Principū</abbr><expan>principum</expan></choice></w>
                        <w lemma="sceleratus" msd="AGPM"><choice><abbr>ſceleratoꝝ</abbr><expan>sceleratorum</expan></choice></w><pc>.</pc>
                        <w lemma="senex" msd="NGPM"><choice><abbr>ſenū</abbr><expan>senum</expan></choice></w>
                        <w lemma="iudicium" msd="NAPN">iudicia</w>
                        <w lemma="reprehendo" msd="VPAP-SNM"><choice><abbr>rep<lb break="no" />hendenſʼ</abbr><expan>reprehendens</expan></choice></w><pc>.</pc>
                        <w lemma="castitas" msd="NASF"><choice><abbr>caſtitatē</abbr><expan>castitatem</expan></choice></w>
                        <w lemma="femina" msd="NGSF">feminé</w>
                        <w lemma="revelo" msd="VAPI3S">reuelauit</w><pc>.</pc>
                        <w lemma="tres" msd="M"><choice><abbr>Trib;</abbr><expan>tribus</expan></choice></w>
                        <w lemma="hebdomas" msd="NDPF"><choice><abbr>ebdoma<lb break="no" />tib;</abbr><expan>hebdomadibus</expan></choice></w>
                        <w lemma="dies" msd="NGPM"><choice><abbr>dierū</abbr><expan>dierum</expan></choice></w><pc>.</pc>
                        <w lemma="exoro" msd="VPAP-SNM">exoranſ</w>
                        <w lemma="pro" msd="P"><choice><abbr>ꝑ</abbr><expan>pro</expan></choice></w><w lemma="populus" msd="NDSM"><choice><abbr>ꝑpło</abbr><expan>populo</expan></choice></w>
                        <w lemma="ieiuno" msd="VAPI3S">ieiunauit</w><pc>.</pc>
                        <w lemma="simulacrum" msd="NASN"><choice><abbr>Simulacrū</abbr><expan>simulacrum</expan></choice></w>
                        <lb />
                        <w lemma="Bel" msd="NGSM">beliſ</w>
                        <w lemma="divinus" msd="AGSF">diuine-</w>
                        <w lemma="aspiratio" msd="NGSF">aſpirationiſ</w>
                        <w lemma="argumentum" msd="NDSN"><choice><abbr>argumento</abbr><expan>argumento</expan></choice></w>
                        <w lemma="elido" msd="VAPI3S">eliſit</w><pc>.</pc>
                        <w lemma="draco" msd="NASM"><choice><abbr>dra<lb break="no" />conē</abbr><expan>draconem</expan></choice></w>
                        <w lemma="Babylonia" msd="NGSF">babiloniæ</w>
                        <w lemma="numen" msd="NASN">numen</w>
                        <w lemma="is" msd="RP3GSF"><choice><abbr>eiuſdē</abbr><expan>eiusdem</expan></choice></w>
                        <w lemma="gens" msd="NGSF">gentiſ</w><pc>.</pc>
                        <w lemma="offa" msd="NDSF">offa</w><pc>.</pc>
                        <w lemma="pix" msd="NDSF">pice</w><pc>.</pc>
                        <lb />
                        <w lemma="adeps" msd="NDSF">adipe-</w>
                        <w lemma="capillus" msd="NDPM">capilliſ</w>
                        <w lemma="conficio" msd="VPSP-ASF">confecta</w>
                        <w lemma="divinus" msd="AGSF">diuinæ</w>
                        <w lemma="mens" msd="NGSF">mentis</w>
                        <w lemma="instinctus" msd="NDSM">inſtinctu</w>
                        <lb />
                        <w lemma="incredibilis" msd="ADSF">incredibili</w>
                        <w lemma="admiratio" msd="NDSF"><choice><abbr>ammirationē</abbr><expan>admirationem</expan></choice></w>
                        <w lemma="dirumpo" msd="VAPI3S">dirupit</w><pc>.</pc>
                        <w lemma="in" msd="P">In</w>
                        <w lemma="lacus" msd="NASM"><choice><abbr>lacū</abbr><expan>lacum</expan></choice></w>
                        <w lemma="mitto" msd="VPSP-SNM">miſſis</w>
                        </ab>
                    </div>
                </div>
            </div>
        </body>
    </text>
</TEI>'''

root = ET.fromstring(full_xml.encode('utf-8'))
print('XML is well-formed! Root:', root.tag)

with open('transcription/data/raw_xml/Vat.lat.629_0016_fa_0003v.xml', 'w', encoding='utf-8') as f:
    f.write(full_xml)
print('Successfully wrote transcription/data/raw_xml/Vat.lat.629_0016_fa_0003v.xml')

with open('transcription/XML Transcription/Vat.lat.629_0016_fa_0003v.xml', 'w', encoding='utf-8') as f:
    f.write(full_xml)
print('Successfully wrote transcription/XML Transcription/Vat.lat.629_0016_fa_0003v.xml')
