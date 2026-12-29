"""Sort a question into the KPSC taxonomy (subject > section > topic) with a specific subtopic.

Each rule: (subject code, section, topic, weight, [regex, ...]). A regex may carry a subtopic label as "Label=>regex".
The topic with the highest total weight wins; Karnataka words steer geography, history and schemes to the Karnataka subjects.
"""
import re

SUBJECTS = {"POL": "Indian Polity", "IH": "Indian History", "KH": "Karnataka History", "IG": "Indian Geography",
            "KG": "Karnataka Geography", "WG": "World Geography", "IE": "Indian Economy", "KE": "Karnataka Economy",
            "SCI": "General Science", "ENV": "Environment and Ecology", "GK": "General Knowledge", "CA": "Current Affairs",
            "KGS": "Karnataka Government Schemes", "IGS": "Indian Government Schemes", "AC": "Art and Culture",
            "COMP": "Computer Knowledge", "MATH": "Mathematics and Quantitative Aptitude", "REAS": "Reasoning",
            "ENG": "English Language", "KAN": "Kannada Language", "SOC": "Society and Social Issues", "MISC": "Miscellaneous"}

R = []


def rule(code, section, topic, weight, *pats):
    R.append((code, section, topic, weight, [p.split('=>', 1) if '=>' in p else [None, p] for p in pats]))


# ------------------------------------------------------------------ Polity
rule('POL', 'Constitutional Framework', 'Historical Background', 3, r'regulating act', r"pitt'?s india act", r'charter act', r'government of india act', r'indian councils act', r'morley[- ]minto', r'montagu[- ]chelmsford', r'cabinet mission', r'mountbatten plan', r'indian independence act')
rule('POL', 'Constitutional Framework', 'Constituent Assembly', 4, r'constituent assembly', r'drafting committee', r'objectives? resolution')
rule('POL', 'Constitutional Framework', 'Preamble', 4, r'preamble', r'sovereign,? socialist')
rule('POL', 'Constitutional Framework', 'Schedules of the Constitution', 3, r'(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twelfth|\d+(?:st|nd|rd|th)) schedule', r'schedule of the (?:indian )?constitution')
rule('POL', 'Constitutional Framework', 'Important Articles', 1, r'\barticles? \d{1,3}[A-Z]?\b', r'constitution of india', r'indian constitution')
rule('POL', 'Constitutional Framework', 'Constitutional Amendments', 3, r'\d{1,3}(?:st|nd|rd|th) (?:constitutional )?amendment', r'constitution(?:al)? amendment', r'amendment act')
rule('POL', 'Constitutional Framework', 'Federal System', 3, r'\bfederal', r'quasi[- ]federal', r'unitary feature')
rule('POL', 'Constitutional Framework', 'Basic Structure', 4, r'basic structure', r'kesavananda')
rule('POL', 'Constitutional Framework', 'Salient Features', 2, r'parliamentary (?:form|system|government)', r'features of (?:the )?(?:indian )?constitution', r'borrowed from')
rule('POL', 'Rights and Duties', 'Fundamental Rights', 4, r'fundamental rights?', r'right to (?:equality|freedom|life|privacy|constitutional remed|education)', r'\bwrits?\b', r'habeas corpus', r'mandamus', r'certiorari', r'quo warranto', r'untouchability', r'\barticles? (?:1[4-9]|2\d|3[0-2])\b')
rule('POL', 'Rights and Duties', 'Directive Principles of State Policy', 4, r'directive principles?', r'\bDPSP', r'uniform civil code', r'\barticles? (?:3[6-9]|4\d|5[01])\b')
rule('POL', 'Rights and Duties', 'Fundamental Duties', 5, r'fundamental dut', r'article 51\s?A')
rule('POL', 'Rights and Duties', 'Citizenship', 4, r'citizenship', r'overseas citizen')
rule('POL', 'Union Government', 'President', 3, r'president of india', r"president'?s (?:rule|power|veto)", r'pocket veto', r'absolute veto', r'suspensive veto', r'\bveto\b', r'ordinance', r'impeachment', r'pardon', r'electoral college')
rule('POL', 'Union Government', 'Vice-President', 4, r'vice[- ]president')
rule('POL', 'Union Government', 'Prime Minister', 1, r'prime minister')
rule('POL', 'Union Government', 'Council of Ministers', 3, r'council of ministers', r'union cabinet', r'collective responsibility', r'nominal and real executive', r'real executive')
rule('POL', 'Union Government', 'Parliament', 3, r'parliament', r'money bill', r'joint sitting', r'zero hour', r'question hour', r'adjournment', r'quorum', r'public accounts? committee', r'estimates committee', r'committee on public undertakings?', r'financial committees?', r'\bspeaker\b', r'prorogu', r'sine die', r'\bsessions? of parliament', r'parliamentary committee')
rule('POL', 'Union Government', 'Lok Sabha', 4, r'lok sabha')
rule('POL', 'Union Government', 'Rajya Sabha', 4, r'rajya sabha', r'council of states')
rule('POL', 'Union Government', 'Supreme Court', 4, r'supreme court', r'chief justice of india')
rule('POL', 'Union Government', 'Judiciary', 3, r'judicial review', r'judiciary', r'public interest litigation', r'\bPIL\b', r'lok adalat', r'tribunals?', r'collegium', r'\bjudges?\b')
rule('POL', 'State Government', 'Governor', 4, r'(?<!general )(?<!rbi )(?<!bank )\bgovernors?\b(?![- ]general)(?! of (?:the )?(?:rbi|reserve bank))')
rule('POL', 'State Government', 'Chief Minister', 4, r'chief minister')
rule('POL', 'State Government', 'State Legislature', 4, r'legislative assembly', r'legislative council', r'state legislature', r'vidhana (?:sabha|parishad)', r'bicameral', r'\bMLAs?\b')
rule('POL', 'State Government', 'High Courts', 4, r'high courts?')
rule('POL', 'Local Government', 'Panchayati Raj', 5, r'Panchayati Raj=>panchayati? raj', r'Gram Sabha=>gram(?:a)? sabha', r'Gram Panchayat=>gram(?:a)? panchayat', r'Zilla Panchayat=>zilla', r'Taluk Panchayat=>taluk panchayat', r'73rd Amendment=>73(?:rd)? (?:constitutional )?amendment', r'Balwant Rai Mehta=>balwant', r'Ashok Mehta Committee=>ashok(?:a)? mehta', r'G.V.K. Rao Committee=>g\.?\s?v\.?\s?k\.? rao', r'L.M. Singhvi Committee=>singhvi', r'PESA Act=>\bPESA\b', r'Panchayat=>panchayats?', r'Article 243=>article 243(?!\s?[P-Z])')
rule('POL', 'Local Government', 'Municipal Administration', 5, r'municipal', r'nagar (?:panchayat|palike)', r'74th (?:constitutional )?amendment', r'urban local bod', r'city corporation', r'\bward committee')
rule('POL', 'Constitutional and Statutory Bodies', 'Election Commission', 4, r'election commission', r'model code of conduct', r'\bEVM', r'\bVVPAT', r'delimitation commission', r'delimitation')
rule('POL', 'Constitutional and Statutory Bodies', 'UPSC and State PSC', 4, r'public service commission', r'\bUPSC\b', r'\bKPSC\b')
rule('POL', 'Constitutional and Statutory Bodies', 'CAG', 5, r'comptroller', r'auditor[- ]general', r'\bCAG\b')
rule('POL', 'Constitutional and Statutory Bodies', 'Finance Commission', 5, r'finance commission')
rule('POL', 'Constitutional and Statutory Bodies', 'Constitutional Bodies', 3, r'attorney[- ]general', r'advocate[- ]general', r'national commission for (?:scheduled|backward)', r'constitutional bod')
rule('POL', 'Constitutional and Statutory Bodies', 'Statutory Bodies', 3, r'human rights commission', r'\bNHRC\b', r'lokayukta', r'lokpal', r'vigilance commission', r'\bCBI\b', r'national commission for women', r'information commission', r'statutory bod')
rule('POL', 'Centre-State Relations and Emergency', 'Centre-State Relations', 4, r'centre[- ]state', r'sarkaria', r'punchhi', r'inter[- ]state council', r'union list', r'state list', r'concurrent list')
rule('POL', 'Centre-State Relations and Emergency', 'Emergency Provisions', 4, r'national emergency', r'emergency provision', r'article (?:352|356|360)', r'financial emergency', r"president'?s rule")
rule('POL', 'Governance and Laws', 'Important Acts and Laws', 2, r'right to information', r'\bRTI\b', r'\bPOCSO\b', r'nyaya sanhita', r'nagarik suraksha', r'sakshya adhiniyam', r'indian penal code', r'\bIPC\b', r'criminal procedure', r'dowry prohibition', r'atrocities', r'consumer protection', r'\bact,? (?:19|20)\d\d\b', r'information technology act', r'juvenile justice')
rule('POL', 'Governance and Laws', 'Elections and Parties', 3, r'anti[- ]defection', r'tenth schedule', r'political part', r'\bNOTA\b', r'by[- ]election', r'general election', r'electoral bond')
rule('POL', 'Governance and Laws', 'Governance', 2, r'e[- ]governance', r"citizens?'? charter", r'good governance', r'social audit', r'\bBhoomi\b', r'transparency')
rule('POL', 'Governance and Laws', 'Public Administration', 2, r'Ethics and Integrity=>\b(?:ethic|integrity|honesty|conflict of interest|bribe|corruption)', r'Ethics and Integrity=>your (?:daughter|son|friend|relative|superior|colleague|boss)', r'Ethics and Integrity=>you are (?:a|an|the) (?:officer|police|district|public servant)', r'civil service', r'bureaucra', r'public administration')

# ------------------------------------------------------------------ Indian history
rule('IH', 'Ancient India', 'Prehistoric Period', 4, r'pal(?:a)?eolithic', r'mesolithic', r'neolithic', r'chalcolithic', r'stone age', r'megalith', r'microlith', r'new stone age', r'old stone age', r'iron age', r'bronze age')
rule('IH', 'Ancient India', 'Indus Valley Civilization', 5, r'harappa', r'indus valley', r'mohenjo', r'lothal', r'dholavira', r'kalibangan', r'rakhigarhi', r'indus civili[sz]ation')
rule('IH', 'Ancient India', 'Vedic Period', 4, r'\bvedic\b', r'rig ?veda', r'sama ?veda', r'yajur ?veda', r'atharva ?veda', r'upanishad', r'\baryans?\b', r'sabha and samiti', r'\bvedas?\b')
rule('IH', 'Ancient India', 'Buddhism and Jainism', 4, r'buddh', r'\bjain', r'mahavira', r'tirthankara', r'\bsangha\b', r'bodh ?gaya', r'gautama', r'tripitaka', r'mahayana', r'hinayana')
rule('IH', 'Ancient India', 'Mahajanapadas', 4, r'mahajanapada', r'magadh', r'haryanka', r'shishunaga', r'\bnandas?\b', r'bimbisara', r'ajatashatru')
rule('IH', 'Ancient India', 'Mauryan Empire', 4, r'maurya', r'ashoka', r'kautilya', r'chanakya', r'arthashastra', r'megasthenes', r'bindusara', r'indica')
rule('IH', 'Ancient India', 'Post-Mauryan Period', 4, r'shunga', r'\bkanva', r'kushan', r'kanishka', r'indo[- ]greek', r'sakas?\b')
rule('IH', 'Ancient India', 'Gupta Empire', 4, r'\bgupta', r'samudragupta', r'chandragupta ii', r'fa[- ]?hien', r'faxian', r'kalidasa', r'aryabhata', r'nalanda')
rule('IH', 'Ancient India', 'South Indian Dynasties', 4, r'pallava', r'\bcholas?\b', r'pandya', r'\bcheras?\b', r'sangam', r'mahendravarman', r'rajaraja', r'rajendra chola')
rule('IH', 'Ancient India', 'Ancient Literature and Sources', 2, r'\bpuranas?\b', r'mahabharata', r'ramayana', r'ancient (?:text|literature|script)', r'brahmi', r'kharosthi', r'\bscripts?\b')
rule('IH', 'Medieval India', 'Early Medieval Kingdoms', 3, r'rajputs?', r'\bpalas?\b', r'pratihara', r'harsha', r'vardhana', r'tripartite')
rule('IH', 'Medieval India', 'Delhi Sultanate', 4, r'sultanate', r'slave dynasty', r'mamluk', r'aibak', r'iltutmish', r'razi(?:y)?a', r'balban', r'khalji', r'khilji', r'tughlaq', r'sayyid dynasty', r'\blodi\b', r'alauddin', r'qutub[- ]?minar')
rule('IH', 'Medieval India', 'Mughal Empire', 4, r'mughal', r'babur', r'humayun', r'\bakbar', r'jahangir', r'shah ?jahan', r'aurangzeb', r'sher shah', r'din[- ]i[- ]ilahi', r'mansab', r'din[- ]panah', r'fatehpur')
rule('IH', 'Medieval India', 'Bhakti and Sufi Movements', 4, r'bhakti', r'\bsufi', r'kabir', r'guru nanak', r'mirabai', r'chaitanya', r'tulsidas', r'chishti', r'nizamuddin', r'surdas')
rule('IH', 'Medieval India', 'Marathas', 4, r'maratha', r'shivaji', r'peshwa', r'salher', r'pratapgad', r'purandar')
rule('IH', 'Medieval India', 'Foreign Travellers', 4, r'ibn battuta', r'marco polo', r'nikitin', r'abdur razzaq', r'domingo paes', r'nuniz', r'hiuen ?tsang', r'xuanzang', r'al[- ]?biruni', r'foreign travell')
rule('IH', 'Modern India', 'European Arrival', 4, r'portuguese', r'vasco da gama', r'\bdutch\b', r'east india company', r'french east', r'carnatic war', r'danish', r'albuquerque')
rule('IH', 'Modern India', 'British Expansion', 4, r'plassey', r'buxar', r'subsidiary alliance', r'doctrine of lapse', r'anglo[- ]maratha', r'anglo[- ]sikh', r'permanent settlement', r'ryotwari', r'mahalwari', r'dual government')
rule('IH', 'Modern India', 'Governor-Generals and Viceroys', 4, r'governor[- ]generals?', r'viceroys?', r'Lord Ripon=>lord ripon', r'Lord Curzon=>lord curzon', r'Lord Dalhousie=>lord dalhousie', r'Lord Wellesley=>lord wellesley', r'Lord Cornwallis=>lord cornwallis', r'Lord William Bentinck=>bentinck', r'Lord Lytton=>lord lytton', r'Lord Irwin=>lord irwin', r'Lord Canning=>lord canning', r'lord (?:amherst|auckland|ellenborough|hastings|minto|linlithgow|wavell|mountbatten|chelmsford|hardinge|reading|mayo|elgin)')
rule('IH', 'Modern India', 'Revolt of 1857', 5, r'\b1857\b', r'sepoy mutiny', r'first war of (?:indian )?independence', r'mangal pandey', r'rani (?:of jhansi|lakshmi ?bai)', r'tantia tope', r'nana saheb', r'begum hazrat', r'kunwar singh', r'bahadur shah zafar')
rule('IH', 'Modern India', 'Social and Religious Reform Movements', 4, r'brahmo samaj', r'arya samaj', r'ram ?mohan roy', r'vidyasagar', r'jyotiba phule', r'satyashodhak', r'prarthana samaj', r'ramakrishna mission', r'vivekananda', r'theosophical', r'young bengal', r'derozio', r'\bsati\b', r'widow remarriage', r'aligarh movement', r'sayyid ahmad', r'narayana guru', r'social reform')
rule('IH', 'Modern India', 'Indian National Congress', 4, r'indian national congress', r'a\.? ?o\.? hume', r'moderates', r'extremists', r'surat split', r'congress session', r'lucknow pact', r'establishment of the (?:indian national )?congress')
rule('IH', 'Modern India', 'Freedom Movement', 3, r'swadeshi', r'partition of bengal', r'home rule', r'khilafat', r'simon commission', r'nehru report', r'round table', r'poona pact', r'quit india', r'cripps', r'august offer', r'wavell plan', r'\bINA\b', r'subhas', r'azad hind', r'rowlatt', r'jallianwala', r'freedom (?:movement|struggle|fighter)', r'national movement')
rule('IH', 'Modern India', 'Gandhian Era', 4, r'gandhi(?!nagar)', r'non[- ]co[- ]?operation', r'civil disobedience', r'salt satyagraha', r'dandi', r'champaran', r'kheda', r'ahmedabad mill', r'satyagraha')
rule('IH', 'Modern India', 'Revolutionary Movements', 4, r'bhagat singh', r'chandra ?shekhar azad', r'kakori', r'ghadar', r'anushilan', r'chittagong', r'hindustan (?:socialist )?republican', r'rash behari', r'sachin(?:dra)? (?:nath )?sanyal', r'khudiram', r'alipore', r'revolutionar')
rule('IH', 'Modern India', 'Peasant and Tribal Movements', 4, r'santhal', r'\bmunda\b', r'birsa', r'ulgulan', r'tebhaga', r'telangana movement', r'moplah', r'indigo', r'bardoli', r'tribal (?:revolt|uprising|rebellion)', r'peasant (?:movement|revolt)', r'pabna', r'kuka movement')
rule('IH', 'Modern India', 'Press and Education', 3, r"wood'?s despatch", r'hunter commission', r'macaulay', r'sadler commission', r'hartog', r'sargent', r'vernacular press', r'newspaper (?:started|founded|published)')
rule('IH', 'Modern India', 'Post-Independence India', 3, r'princely states', r'states reorgani[sz]ation', r'fazal ali', r'linguistic states?', r'operation polo')
rule('IH', 'Modern India', 'Important Personalities', 1, r'\btilak\b', r'gokhale', r'\bnehru\b', r'sardar patel', r'ambedkar', r'naoroji', r'annie besant', r'tagore', r'sarojini')

# ------------------------------------------------------------------ Karnataka history
rule('KH', 'Ancient Karnataka', 'Ancient Karnataka', 3, r'brahmagiri', r'chandravalli', r'sanganakallu', r'maski', r'lingasugur', r'hallur', r'tekkalakota', r'piklihal')
rule('KH', 'Ancient Karnataka', 'Satavahanas', 5, r'satavahana', r'sanati')
rule('KH', 'Ancient Karnataka', 'Kadambas', 5, r'kadamba', r'mayura ?sharma', r'mayuravarma', r'banavasi', r'talagunda')
rule('KH', 'Ancient Karnataka', 'Western Gangas', 5, r'western gangas?', r'talakad', r'gangas of', r'chavundaraya', r'gommateshwara', r'shravanabelagola', r'\bgangas\b')
rule('KH', 'Early Medieval Karnataka', 'Badami Chalukyas', 5, r'badami', r'pulake[sc]hi', r'aihole', r'pattadakal', r'vatapi', r'chalukyas? of badami', r'early chalukya', r'mangalesha', r'vikramaditya ii\b', r'\bchalukyas?\b')
rule('KH', 'Early Medieval Karnataka', 'Rashtrakutas', 5, r'rashtrakuta', r'amoghavarsha', r'kavirajamarga', r'dantidurga', r'manyakheta', r'malkhed', r'kailasa(?:natha)? temple')
rule('KH', 'Early Medieval Karnataka', 'Kalyana Chalukyas', 5, r'kalyan(?:a|i) chalukya', r'chalukyas of kalyan', r'vikramaditya vi', r'vijnaneshwara', r'mitakshara', r'bilhana')
rule('KH', 'Early Medieval Karnataka', 'Hoysalas', 5, r'hoysala', r'\bbelur\b', r'halebid', r'somanathapura', r'vishnuvardhana', r'ballala', r'dwarasamudra')
rule('KH', 'Early Medieval Karnataka', 'Sevunas', 5, r'sevuna', r'seuna', r'yadavas? of devagiri')
rule('KH', 'Early Medieval Karnataka', 'Kalachuris', 5, r'kalachuri', r'bijjala')
rule('KH', 'Medieval Karnataka', 'Vijayanagara Empire', 5, r'vijayanagar', r'hampi', r'krishnadeva ?raya', r'harihara and bukka', r'\bsangama', r'saluva', r'tuluva', r'aravidu', r'tal(?:l)?ikota', r'rakkasa', r'amaranayaka', r'ayagar', r'deva ?raya')
rule('KH', 'Medieval Karnataka', 'Bahmani Kingdom', 5, r'bahmani', r'mahmud gawan', r'gulbarga', r'kalaburagi', r'\bbidar\b')
rule('KH', 'Medieval Karnataka', 'Adil Shahi Dynasty', 5, r'adil ?shah', r'bijapur', r'vijayapura', r'gol gumbaz', r'ibrahim rauza')
rule('KH', 'Medieval Karnataka', 'Keladi Nayakas', 5, r'keladi', r'ikkeri', r'chennammaji', r'shivappa nayaka')
rule('KH', 'Medieval Karnataka', 'Vachana Movement', 5, r'vachana', r'basavanna', r'basaveshwara', r'allama prabhu', r'akka mahadevi', r'anubhava mantapa', r'sharana', r'lingayat', r'virashaiva', r'veerashaiva')
rule('KH', 'Medieval Karnataka', 'Haridasa Movement', 5, r'haridasa', r'purandara', r'kanakadasa', r'vyasaraya', r'madhvacharya', r'dasa sahitya')
rule('KH', 'Modern Karnataka', 'Wodeyars of Mysore', 4, r'wod(?:e)?yar', r'wadiyar', r'chikkadevaraja', r'krishnaraja', r'nalvadi', r'mysore (?:kingdom|state|representative assembly|princely)', r'dewans? of mysore', r'mirza ismail', r'visvesvaraya', r'sheshadri iyer')
rule('KH', 'Modern Karnataka', 'Hyder Ali and Tipu Sultan', 5, r'hyder ali', r'haidar ali', r'tipu', r'srirangapatna', r'seringapatam', r'anglo[- ]mysore', r'treaty of mangalore')
rule('KH', 'Modern Karnataka', 'Freedom Movement in Karnataka', 4, r'kittur', r'chennamma', r'sangolli', r'rayanna', r'shivapura', r'vidurashwatha', r'\bisur\b', r'halagali', r'mysore chalo', r'belgaum (?:congress )?session', r'dhondia', r'bedas')
rule('KH', 'Modern Karnataka', 'Karnataka Unification', 5, r'unification of karnataka', r'karnataka unification', r'ekikarana', r'aluru venkata', r'vidyavardhaka', r'vishala karnataka', r'renamed (?:as )?karnataka', r'dhar commission', r'dhar committee')
rule('KH', 'Modern Karnataka', 'Social Reform in Karnataka', 3, r'havanur', r'miller committee', r'backward classes commission')
rule('KH', 'Modern Karnataka', 'Land Reforms in Karnataka', 4, r'karnataka land reforms?', r'land reforms? act,? 1961', r'devaraj urs')
rule('KH', 'Sources', 'Inscriptions and Literature', 3, r'halmidi', r'inscription', r'shasana', r'copper plate')
rule('KH', 'Sources', 'Monuments and Architecture', 2, r'monument in karnataka', r'temple in karnataka')

# ------------------------------------------------------------------ Geography (India / Karnataka / World)
GEO = [
    ('Physical Geography', "Earth's Structure", 3, [r'\bcrust\b', r'\bmantle\b', r'\bcore of the earth', r'lithosphere', r'interior of the earth']),
    ('Physical Geography', 'Geomorphology', 3, [r'plate tectonic', r'volcan', r'earthquake', r'\brocks?\b', r'igneous', r'sedimentary', r'metamorphic', r'weathering', r'erosion', r'landforms?']),
    ('Physical Geography', 'Climate', 3, [r'\bclimate\b', r'rainfall', r'temperature (?:of|in) (?:india|karnataka)', r'cyclone', r'western disturbance', r'humidity']),
    ('Physical Geography', 'Monsoon', 4, [r'monsoon']),
    ('Physical Geography', 'Rivers', 4, [r'\brivers?\b', r'tributar', r'\bdelta\b', r'river basin', r'drainage', r'dendritic', r'origin(?:ates)? (?:of|from|in) the']),
    ('Physical Geography', 'Mountains', 3, [r'mountain', r'himalaya', r'\bpeaks?\b', r'aravalli', r'vindhya', r'satpura', r'\bpass(?:es)?\b']),
    ('Physical Geography', 'Plateaus', 3, [r'plateau', r'deccan']),
    ('Physical Geography', 'Soils', 4, [r'\bsoils?\b', r'laterite', r'alluvial', r'black cotton', r'\bregur\b']),
    ('Physical Geography', 'Natural Vegetation', 3, [r'mangrove', r'evergreen forest', r'deciduous', r'forest types?', r'natural vegetation', r'forest cover']),
    ('Physical Geography', 'Oceans and Coasts', 3, [r'coast(?:al|line)?', r'\bisland', r'lakshadweep', r'andaman', r'\bgulf\b', r'\bbay of\b']),
    ('Economic Geography', 'Agriculture', 3, [r'\bcrops?\b', r'kharif', r'\brabi\b', r'paddy', r'\bwheat\b', r'coffee', r'sugarcane', r'cotton', r'\bragi\b', r'horticulture', r'sericulture', r'plantation', r'cultivat', r'agricultur']),
    ('Economic Geography', 'Irrigation', 3, [r'irrigation', r'canal', r'lift irrigation']),
    ('Economic Geography', 'Minerals', 4, [r'mineral', r'iron ore', r'manganese', r'bauxite', r'\bgold (?:mine|field|reserve)', r'\bcoal\b', r'\bmica\b', r'mining', r'\bmines?\b', r'copper ore']),
    ('Economic Geography', 'Energy Resources', 3, [r'power (?:plant|station|project)', r'thermal power', r'hydro[- ]?electric', r'nuclear power', r'solar (?:park|power)', r'wind (?:energy|power|farm)', r'renewable energy']),
    ('Economic Geography', 'Industries', 3, [r'industr(?:y|ies)', r'steel plant', r'cement', r'textile', r'sugar mill', r'\bIT hub']),
    ('Economic Geography', 'Transport', 3, [r'railway', r'national highway', r'\bports?\b', r'airport', r'waterway', r'\bmetro\b', r'expressway', r'corridor']),
    ('Human Geography', 'Population', 3, [r'census', r'population', r'sex ratio', r'literacy rate', r'density']),
    ('Human Geography', 'Tribes', 3, [r'\btribes?\b', r'tribal (?:group|communit|people)', r'soliga', r'jenu kuruba', r'siddi', r'\btoda\b', r'\bgonds?\b', r'kodava']),
    ('Human Geography', 'Urbanisation', 3, [r'urbani[sz]ation', r'smart cit']),
    ('Conservation', 'National Parks', 4, [r'national parks?', r'tiger reserves?', r'tiger project']),
    ('Conservation', 'Wildlife Sanctuaries', 4, [r'(?:wildlife|bird) sanctuar', r'elephant reserve', r'sanctuar']),
    ('Conservation', 'Biosphere Reserves', 4, [r'biosphere reserve']),
    ('Conservation', 'Ramsar Sites', 4, [r'ramsar']),
    ('Location', 'Location and Boundaries', 3, [r'tropic of (?:cancer|capricorn)', r'latitude', r'longitude', r'border(?:s|ing)?\b', r'standard meridian', r'mcmahon', r'radcliff', r'durand', r'boundary line', r'neighbou?ring (?:state|countr)']),
    ('Location', 'States and Capitals', 2, [r'capital (?:city )?of', r'union territor']),
]
for sec, top, w, pats in GEO:
    rule('IG', sec, top, w, *pats)
KG_MAP = {'Climate': ('Physical', 'Climate'), 'Monsoon': ('Physical', 'Climate'), 'Soils': ('Physical', 'Soil Types'),
          'Rivers': ('Water Resources', 'Major Rivers'), 'Irrigation': ('Water Resources', 'Irrigation'),
          'Agriculture': ('Resources and Economy', 'Agriculture'), 'Minerals': ('Resources and Economy', 'Minerals'),
          'Industries': ('Resources and Economy', 'Industries'), 'Energy Resources': ('Resources and Economy', 'Energy'),
          'Natural Vegetation': ('Resources and Economy', 'Forests'), 'Transport': ('Resources and Economy', 'Transport'),
          'National Parks': ('Conservation', 'National Parks'), 'Wildlife Sanctuaries': ('Conservation', 'Wildlife Sanctuaries'),
          'Biosphere Reserves': ('Conservation', 'National Parks'), 'Ramsar Sites': ('Conservation', 'Wildlife Sanctuaries'),
          'Population': ('Regional', 'Population'), 'Tribes': ('Regional', 'Population'),
          'Location and Boundaries': ('Physical', 'Geographical Location'), 'Oceans and Coasts': ('Physical', 'Coastal Karnataka'),
          'Mountains': ('Physical', 'Western Ghats'), 'Plateaus': ('Physical', 'Physiographic Divisions')}
rule('KG', 'Physical', 'Western Ghats', 5, r'western ghats?', r'sahyadri', r'kudremukh', r'mullayanagiri', r'\bghats?\b', r'charmadi', r'agumbe', r'shiradi')
rule('KG', 'Physical', 'Malnad Region', 5, r'malnad', r'malenadu')
rule('KG', 'Physical', 'Coastal Karnataka', 5, r'coastal karnataka', r'karavali')
rule('KG', 'Water Resources', 'Dams and Reservoirs', 5, r'\bdams?\b', r'reservoir', r'\bKRS\b', r'krishnaraja sagar', r'almatti', r'linganamakki', r'harangi', r'vanivilas', r'tungabhadra dam')
rule('KG', 'Water Resources', 'Important Waterfalls', 5, r'water ?falls?', r'\bjog\b', r'shivanasamudra', r'gokak falls', r'abbey falls', r'unchalli', r'magod', r'\bfalls\b')
rule('KG', 'Water Resources', 'Major Rivers', 3, r'kaveri', r'cauvery', r'tungabhadra', r'sharavathi', r'\bkali river', r'netravati', r'hemavathi', r'kabini', r'malaprabha', r'ghataprabha', r'arkavathi', r'vedavathi', r'aghanashini', r'\bbhima\b')
rule('KG', 'Regional', 'District Geography', 3, r'\bdistricts?\b', r'\btaluks?\b', r'district headquarters')
WG = [('Continents and Countries', 3, [r'\bcontinents?\b', r'countr(?:y|ies) (?:of|in) the world', r'\bstrait\b', r'suez', r'panama', r'capital of (?!india|karnataka)']),
      ('Physical Features', 3, [r'\bdeserts?\b', r'sahara', r'\bamazon\b', r'\bnile\b', r'mississippi', r'yangtze', r'great lakes', r'longest rivers?']),
      ('Climate and Winds', 4, [r'local winds?', r'foehn', r'chinook', r'sirocco', r'mistral', r'\bloo\b', r'trade winds', r'westerlies', r'jet stream', r'el ni[nñ]o', r'la ni[nñ]a']),
      ('Oceans and Seas', 3, [r'\boceans?\b', r'\bseas?\b', r'ocean current', r'\btides?\b']),
      ('Grasslands and Biomes', 4, [r'grasslands?', r'prairie', r'steppe', r'pampas', r'savann?a', r'\bveld', r'\bdowns\b', r'tundra', r'\bbiomes?\b']),
      ('Mapping and Location', 3, [r'\bmaps?\b', r'great circle', r'international date line', r'time zone', r'greenwich']),
      ('Solar System and Universe', 4, [r'solar system', r'\bplanets?\b', r'\bgalax', r'\bstars?\b', r'\bcomet', r'asteroid', r'\beclipse', r'\bmoon\b', r'\bsun\b', r'light year', r'black hole', r'universe'])]
for top, w, pats in WG:
    rule('WG', 'World Geography', top, w, *pats)

# ------------------------------------------------------------------ Economy
rule('IE', 'Basics', 'National Income', 4, r'\bGDP\b', r'\bGNP\b', r'\bNNP\b', r'\bNDP\b', r'national income', r'per capita income', r'gross (?:domestic|national|value)', r'\bGVA\b', r'depreciation')
rule('IE', 'Basics', 'Economic Growth and Development', 2, r'economic (?:growth|development)', r'developing countr', r'viksit bharat')
rule('IE', 'Basics', 'Economic Planning', 4, r'five[- ]year plan', r'planning commission', r'\bplan holiday')
rule('IE', 'Basics', 'NITI Aayog', 5, r'niti aayog')
rule('IE', 'Basics', 'Economic Survey and Data', 3, r'economic survey', r'\bNSO\b', r'\bNSSO\b')
rule('IE', 'Money and Banking', 'Banking', 3, r'\bbanks?\b', r'banking', r'\bNPA', r'nabard', r'sidbi', r'regional rural bank', r'payments? bank', r'small finance bank', r'\bdeposit', r'\bloans?\b', r'\bUPI\b', r'digital rupee', r'\bCBDC', r'credit card', r'\bATM\b')
rule('IE', 'Money and Banking', 'Reserve Bank of India', 4, r'reserve bank', r'\bRBI\b')
rule('IE', 'Money and Banking', 'Monetary Policy', 5, r'repo rate', r'reverse repo', r'\bCRR\b', r'\bSLR\b', r'bank rate', r'monetary policy', r'open market operation', r'cash reserve ratio', r'statutory liquidity')
rule('IE', 'Money and Banking', 'Inflation', 5, r'inflation', r'\bCPI\b', r'\bWPI\b', r'deflation', r'stagflation', r'consumer price index', r'wholesale price index')
rule('IE', 'Money and Banking', 'Financial Markets', 4, r'\bSEBI\b', r'stock exchange', r'sensex', r'nifty', r'\bshares?\b', r'\bbonds?\b', r'mutual fund', r'capital market', r'money market')
rule('IE', 'Money and Banking', 'Insurance and Pension', 4, r'insurance', r'pension', r'\bLIC\b', r'\bIRDA', r'\bPFRDA', r'\bNPS\b')
rule('IE', 'Public Finance', 'Budget', 4, r'budget', r'fiscal deficit', r'revenue deficit', r'primary deficit', r'capital expenditure', r'consolidated fund', r'contingency fund')
rule('IE', 'Public Finance', 'Taxation', 4, r'\btax', r'\bcess\b', r'customs duty', r'excise')
rule('IE', 'Public Finance', 'GST', 5, r'\bGST\b', r'goods and services tax')
rule('IE', 'Public Finance', 'Fiscal Policy', 4, r'fiscal policy', r'\bFRBM')
rule('IE', 'Sectors', 'Agriculture', 3, r'minimum support price', r'\bMSP\b', r'green revolution', r'white revolution', r'agricultural (?:marketing|credit|produce)', r'\bAPMC\b', r'e[- ]NAM', r'food security', r'buffer stock', r'\bFCI\b')
rule('IE', 'Sectors', 'Industry', 3, r'\bMSMEs?\b', r'industrial policy', r'make in india', r'\bPLI\b', r'production[- ]linked', r'start[- ]?ups?')
rule('IE', 'Sectors', 'Services', 3, r'service sector', r'tertiary sector')
rule('IE', 'Sectors', 'Infrastructure', 3, r'infrastructure', r'gati ?shakti')
rule('IE', 'Sectors', 'Land Reforms', 4, r'land reforms?', r'land ceiling', r'tenancy', r'bhoodan', r'zamindari abolition', r'land holding')
rule('IE', 'External Sector', 'Foreign Trade', 4, r'\bexports?\b', r'\bimports?\b', r'trade deficit', r'free trade agreement', r'\bFTA\b', r'foreign trade')
rule('IE', 'External Sector', 'Balance of Payments', 5, r'balance of payments?', r'current account', r'capital account', r'forex', r'foreign exchange reserve')
rule('IE', 'External Sector', 'International Organisations', 4, r'\bIMF\b', r'international monetary fund', r'world bank', r'\bWTO\b', r'world trade organi[sz]ation', r'asian development bank', r'\bADB\b', r'\bAIIB\b', r'new development bank', r'\bNDB\b', r'\bMIGA\b', r'\bIFC\b', r'\bOECD\b', r'investment guarantee agency')
rule('IE', 'External Sector', 'Foreign Investment', 4, r'\bFDI\b', r'\bFPI\b', r'foreign (?:direct|portfolio) investment')
rule('IE', 'Social Sector', 'Poverty', 4, r'poverty', r'\bBPL\b', r'multidimensional', r'tendulkar committee', r'rangarajan committee', r'deprived')
rule('IE', 'Social Sector', 'Unemployment', 4, r'unemployment', r'employment', r'labour force', r'\bPLFS\b', r'disguised')
rule('IE', 'Social Sector', 'Human Development', 4, r'human development', r'\bHDI\b')
rule('IE', 'Social Sector', 'Rural Development', 3, r'rural development')
rule('IE', 'Social Sector', 'Cooperatives', 4, r'co[- ]?operative')
rule('IE', 'Economic Theory', 'Microeconomics', 3, r'\bdemand\b', r'\bsupply\b', r'elasticity', r'utility', r'monopol', r'oligopol', r'perfect competition', r'opportunity cost')
rule('IE', 'Economic Theory', 'Macroeconomics', 2, r'multiplier', r'aggregate demand', r'business cycle', r'recession')
rule('KE', 'Karnataka Economy', 'State Economy and Budget', 4, r'karnataka (?:state )?budget', r'\bGSDP\b', r'karnataka(?:\'s)? economy')
rule('KE', 'Karnataka Economy', 'Regional Imbalance', 5, r'nanjundappa', r'regional imbalance', r'article 371\s?J', r'hyderabad[- ]karnataka', r'kalyana karnataka')
rule('KE', 'Karnataka Economy', 'Karnataka Economic Survey', 4, r'karnataka economic survey')
rule('KE', 'Karnataka Economy', 'Industrial Policy', 4, r'karnataka industrial policy')

# ------------------------------------------------------------------ Science
rule('SCI', 'Physics', 'Mechanics', 3, r'\bforce\b', r'\bmotion\b', r"newton'?s", r'velocity', r'acceleration', r'momentum', r'gravit', r'friction', r'buoyan', r'archimedes', r'\blevers?\b', r'free fall', r'\bmass\b', r'\binertia\b', r'kinetic energy', r'potential energy')
rule('SCI', 'Physics', 'Heat and Thermodynamics', 3, r'\bheat\b', r'thermometer', r'celsius', r'fahrenheit', r'specific heat', r'latent heat', r'conduction', r'convection', r'evaporat', r'boiling point', r'melting point', r'cools? (?:down|faster)')
rule('SCI', 'Physics', 'Light and Optics', 4, r'\blight\b', r'\blens', r'\bmirrors?\b', r'reflection', r'refraction', r'dispersion', r'rainbow', r'myopia', r'hypermetropia', r'total internal')
rule('SCI', 'Physics', 'Sound', 4, r'\bsound\b', r'\becho', r'frequency', r'ultrasound', r'decibel', r'\bsonar\b', r'doppler')
rule('SCI', 'Physics', 'Electricity and Magnetism', 4, r'electric', r'\bcurrent\b', r'voltage', r'resistan', r'\bohm', r'resistors?', r'circuit', r'magnet', r'\bfuse\b', r'transformer', r'generator', r'induction', r'battery', r'fairy lights?')
rule('SCI', 'Physics', 'Modern Physics', 4, r'radioactiv', r'nuclear (?:fission|fusion|reactor)', r'\bfission\b', r'\bfusion\b', r'x[- ]rays?', r'semiconductor', r'\blaser', r'photon', r'quantum', r'electromagnetic (?:wave|radiation|spectrum)', r'radio waves', r'microwaves', r'ultraviolet', r'gamma')
rule('SCI', 'Physics', 'Units and Measurement', 4, r'\bSI unit', r'unit of', r'measured in', r'measuring instrument')
rule('SCI', 'Chemistry', 'Atoms and Molecules', 3, r'\batoms?\b', r'molecul', r'proton', r'neutron', r'electrons?', r'isotope', r'valency', r'atomic (?:number|mass)')
rule('SCI', 'Chemistry', 'Periodic Table and Elements', 3, r'periodic table', r'\belements?\b', r'noble gas', r'halogen', r'\bhelium\b', r'hydrogen', r'oxygen', r'nitrogen', r'chlorine', r'sodium', r'potassium', r'calcium', r'carbon(?! credit| tax| emission| neutral)')
rule('SCI', 'Chemistry', 'Acids, Bases and Salts', 4, r'\bacids?\b', r'\bbases?\b', r'alkali', r'\bpH\b', r'\bsalts?\b', r'neutrali[sz]', r'baking soda', r'washing soda', r'bleaching powder', r'sodium chloride', r'saturated solution')
rule('SCI', 'Chemistry', 'Chemical Reactions', 3, r'reaction', r'oxidation', r'reduction', r'catalyst', r'combustion', r'corrosion', r'rusting', r'electrolysis', r'fermentation')
rule('SCI', 'Chemistry', 'Metals and Non-metals', 3, r'\bmetals?\b', r'\balloys?\b', r'\bores?\b', r'metallurgy', r'non[- ]metal')
rule('SCI', 'Chemistry', 'Organic Chemistry', 3, r'hydrocarbon', r'carbon compound', r'methane', r'ethane', r'\bpolymer', r'plastic', r'\bsoaps?\b', r'detergent', r'ethanol', r'bioethanol')
rule('SCI', 'Chemistry', 'Chemistry in Everyday Life', 3, r'fertili[sz]er', r'pesticide', r'\bglass\b', r'\bLPG\b', r'\bCNG\b', r'\bfuel', r'dichromate', r'permanganate')
rule('SCI', 'Biology', 'Cell Biology', 4, r'\bcells?\b(?! phone)', r'mitochondri', r'organelle', r'ribosome', r'golgi', r'cell division', r'mitosis', r'meiosis')
rule('SCI', 'Biology', 'Genetics', 4, r'\bgenes?\b', r'\bDNA\b', r'\bRNA\b', r'heredit', r'mendel', r'genetic', r'chromosom', r'mutation')
rule('SCI', 'Biology', 'Plant Biology', 3, r'photosynthesis', r'\bplants?\b', r'xylem', r'phloem', r'chlorophyll', r'pollination', r'\bseeds?\b', r'germination', r'transpiration', r'stomata', r'bryophyte', r'pteridophyte', r'\broots?\b', r'\bleaf\b', r'\bleaves\b', r'\bflowers?\b')
rule('SCI', 'Biology', 'Animal Kingdom', 3, r'mammal', r'reptile', r'amphibian', r'vertebrate', r'invertebrate', r'\binsects?\b', r'animal kingdom', r'\bspecies of\b')
rule('SCI', 'Biology', 'Microorganisms', 4, r'bacteri', r'\bvirus', r'\bfungi', r'protozoa', r'\balgae', r'microb', r'micro[- ]?organism')
rule('SCI', 'Biology', 'Biotechnology', 4, r'biotechnolog', r'golden rice', r'genetically modified', r'\bGM (?:crop|mustard|cotton)', r'cloning', r'stem cell', r'crispr', r'genetic engineering', r'\bPCR\b', r'polymerase chain', r'gene therapy', r'\bRNA interference', r'\bRNAi\b')
rule('SCI', 'Biology', 'Evolution', 4, r'evolution', r'darwin', r'natural selection', r'fossil')
rule('SCI', 'Human Physiology', 'Nutrition and Vitamins', 4, r'vitamin', r'protein', r'carbohydrate', r'deficiency', r'nutrition', r'scurvy', r'rickets', r'beri[- ]?beri', r'kwashiorkor', r'marasmus', r'night blindness', r'goitre', r'\banaemi', r'\banemi')
rule('SCI', 'Human Physiology', 'Digestive System', 4, r'digest', r'stomach', r'\bliver\b', r'pancrea', r'intestin', r'saliva', r'\bbile\b', r'enzyme', r'indigestion')
rule('SCI', 'Human Physiology', 'Circulatory System', 4, r'\bblood\b', r'\bheart\b', r'arter', r'\bveins?\b', r'ha?emoglobin', r'\bRBCs?\b', r'\bWBCs?\b', r'platelet', r'blood group')
rule('SCI', 'Human Physiology', 'Nervous System', 4, r'\bbrain\b', r'\bnerves?\b', r'neuron', r'spinal cord', r'cerebr', r'cerebellum', r'medulla', r'consciousness')
rule('SCI', 'Human Physiology', 'Endocrine System', 4, r'hormone', r'\bglands?\b', r'insulin', r'thyroid', r'adrenal', r'pituitar', r'glucagon', r'hypoglyc', r'hyperglyc')
rule('SCI', 'Human Physiology', 'Diseases and Health', 3, r'disease', r'malaria', r'tuberculosis', r'dengue', r'\bHIV\b', r'\bAIDS\b', r'cancer', r'diabetes', r'hepatitis', r'cholera', r'typhoid', r'polio', r'measles', r'covid', r'\bSTIs?\b', r'ringworm', r'infection', r'pathogen', r'jaundice', r'dysentery', r'\bMRI\b', r'\bECG\b', r'\bCT scan')
rule('SCI', 'Human Physiology', 'Immunity and Vaccines', 4, r'vaccin', r'immunity', r'antibod', r'antigen', r'\bBCG\b', r'immuni[sz]ation')
rule('SCI', 'Human Physiology', 'Human Body', 3, r'\bbones?\b', r'skeleton', r'muscle', r'kidney', r'\blungs?\b', r'respirat', r'excret', r'human (?:eye|ear|body)', r'\bteeth\b', r'enamel', r'\bskin\b')
rule('SCI', 'Technology', 'Science and Technology', 2, r'technolog', r'\bdrones?\b', r'3d print', r'nano', r'semiconductor (?:facility|fab|mission)', r'rare earth')
rule('SCI', 'Technology', 'Defence Technology', 4, r'missile', r'\bagni\b', r'prithvi', r'brahmos', r'\bakash\b', r'\bINS\b', r'submarine', r'aircraft carrier', r'fighter (?:jet|aircraft)', r'\btejas\b', r'\bDRDO\b', r'rafale', r'military exercise', r'\bnaval exercise', r'defence (?:research|technology|exercise)', r'indian (?:army|navy|air force)')
rule('SCI', 'Technology', 'Space Technology', 4, r'\bISRO\b', r'satellites?', r'\brockets?\b', r'launch vehicle', r'\bPSLV', r'\bGSLV', r'\bLVM\s?3', r'chandrayaan', r'gaganyaan', r'aditya[- ]l1', r'mangalyaan', r'\bNASA\b', r'space station', r'space mission', r'spacecraft', r'starlink')

# ------------------------------------------------------------------ Environment
rule('ENV', 'Ecology', 'Ecosystem', 3, r'ecosystem', r'producers?', r'decomposer', r'primary consumer')
rule('ENV', 'Ecology', 'Ecology Concepts', 3, r'ecolog', r'\bniche\b', r'succession', r'keystone', r'ecotone', r'carrying capacity')
rule('ENV', 'Ecology', 'Biodiversity', 3, r'biodiversity', r'endemic', r'hotspot', r'endangered', r'\bIUCN\b', r'red list', r'extinct', r'critically')
rule('ENV', 'Ecology', 'Food Chain', 4, r'food chain', r'food web', r'trophic', r'energy pyramid', r'pyramid of')
rule('ENV', 'Environmental Issues', 'Pollution', 4, r'pollut', r'\bsmog\b', r'acid rain', r'particulate', r'\bPM ?2\.?5', r'\bAQI\b', r'air quality', r'eutrophication', r'biomagnification', r'precipitator', r'radioactive pollutant', r'radon')
rule('ENV', 'Environmental Issues', 'Climate Change', 4, r'climate change', r'global warming', r'greenhouse', r'carbon (?:emission|credit|neutral|tax|footprint|sink)', r'net[- ]zero', r'\bCOP ?\d{1,2}\b', r'paris agreement', r'\bUNFCCC', r'kyoto', r'heat ?wave')
rule('ENV', 'Environmental Issues', 'Ozone and Atmosphere', 4, r'ozone', r'\bCFCs?\b', r'montreal protocol', r'stratosphere', r'troposphere', r'mesosphere', r'atmosphere')
rule('ENV', 'Environmental Issues', 'Waste Management', 4, r'\bwaste\b', r'e[- ]waste', r'landfill', r'compost', r'recycl')
rule('ENV', 'Conservation', 'Conservation', 3, r'conservation', r'afforestation', r'deforestation', r'chipko', r'appiko', r'project tiger', r'project elephant', r'in[- ]situ', r'ex[- ]situ', r'kasturirangan', r'gadgil', r'eco[- ]?sensitive')
rule('ENV', 'Conservation', 'Environmental Laws and Conventions', 4, r'environment(?:al)? protection act', r'wild ?life protection act', r'forest conservation act', r'biological diversity act', r'\bCITES\b', r'nagoya', r'cartagena', r'basel convention', r'stockholm convention', r'rotterdam', r'convention on (?:biological|wetlands)', r'water \(prevention', r'air \(prevention')
rule('ENV', 'Conservation', 'Environmental Organisations', 4, r'\bUNEP\b', r'\bWWF\b', r'\bCPCB\b', r'green tribunal', r'\bNGT\b', r'\bIPCC\b', r'\bGEF\b')

# ------------------------------------------------------------------ GK, current affairs, schemes, culture
rule('GK', 'Static GK', 'Books and Authors', 3, r'\bbooks?\b', r'\bauthor', r'written by', r'\bnovel', r'autobiograph', r'\bwrote\b', r'\bworks? of\b')
rule('GK', 'Static GK', 'Awards and Honours', 3, r'\baward', r'\bprize\b', r'bharat ratna', r'padma', r'nobel', r'jnanpith', r'sahitya akademi', r'phalke', r'booker', r'khel ratna', r'arjuna', r'honou?r(?:ed)?\b')
rule('GK', 'Static GK', 'Sports', 3, r'\bsports?\b', r'cricket', r'football', r'hockey', r'olympic', r'paralympic', r'\bchess\b', r'tennis', r'badminton', r'kabaddi', r'kho[- ]kho', r'wrestl', r'athlet', r'\btrophy\b', r'\bcup\b', r'championship', r'\bplayers?\b', r'grand prix', r'\bgames\b', r'\bmedals?\b')
rule('GK', 'Static GK', 'Important Days', 4, r'(?:world|national|international) [\w\s]{1,30}? day\b', r'observed (?:on|every)', r'celebrated (?:on|every)', r'\bday is\b')
rule('GK', 'Static GK', 'Firsts and Superlatives', 2, r'\bfirst (?:woman|indian|person|state|city|female)', r'\blargest\b', r'\blongest\b', r'\bhighest\b', r'\bsmallest\b', r'\btallest\b')
rule('GK', 'Static GK', 'Organisations and Headquarters', 3, r'headquarter', r'\bUNESCO\b', r'\bWHO\b', r'\bNATO\b', r'\bSAARC\b', r'\bASEAN\b', r'\bBRICS\b', r'\bG ?20\b', r'\bQUAD\b', r'\bSCO\b', r'commonwealth', r'united nations', r'\bUNO?\b', r'secretary[- ]general')
rule('GK', 'Static GK', 'Abbreviations', 5, r'\bexpand\b', r'full form', r'stands? for', r'abbreviation', r'\bexpansion of\b')
rule('GK', 'Static GK', 'Personalities', 1, r'\bknown as\b', r'\bfounder of\b', r'\bfounded by\b')
rule('IGS', 'Indian Government Schemes', 'Welfare Schemes', 3, r'\bschemes?\b', r'\byojana', r'\babhiyan', r'\bmission\b(?! to)', r'programme', r'beti bachao', r'poshan', r'ujjwala', r'vishwakarma', r'stand[- ]up india', r'pm[- ]?svanidhi')
rule('IGS', 'Indian Government Schemes', 'Agriculture Schemes', 4, r'pm[- ]?kisan', r'fasal bima', r'soil health card', r'krishi sinchai', r'kisan credit card', r'agriculture infrastructure fund', r'krishi udan')
rule('IGS', 'Indian Government Schemes', 'Financial Inclusion', 4, r'jan dhan', r'\bmudra\b', r'atal pension', r'jeevan jyoti', r'suraksha bima', r'\bPMJJBY', r'\bPMSBY', r'financial inclusion')
rule('IGS', 'Indian Government Schemes', 'Health Schemes', 4, r'ayushman', r'jan arogya', r'\bPMJAY', r'health mission', r'mission indradhanush', r'jan aushadhi')
rule('IGS', 'Indian Government Schemes', 'Rural Development Schemes', 4, r'mgnrega', r'\bnrega', r'awas yojana', r'\bPMAY', r'jal jeevan', r'swachh bharat', r'gram swaraj', r'\bRGSA\b', r'svamitva', r'land records', r'\bDILRMP', r'deendayal', r'gram sadak')
rule('KGS', 'Karnataka Government Schemes', 'Guarantee Schemes', 6, r'gruha lakshmi', r'griha lakshmi', r'gruha jyothi', r'griha jyoti', r'shakti scheme', r'anna bhagya', r'yuva nidhi', r'guarantee schemes?')
rule('KGS', 'Karnataka Government Schemes', 'Welfare Schemes', 3, r'bhagya lakshmi', r'ksheera bhagya', r'vidya ?nidhi', r'arogya karnataka', r'devaraj urs (?:housing|vasati)', r'kayaka', r'mahila samman')
rule('KGS', 'Karnataka Government Schemes', 'Agriculture Schemes', 3, r'raitha', r'krishi bhagya', r'raita')
rule('AC', 'Art and Culture', 'Architecture and Temples', 3, r'\btemples?\b', r'architecture', r'\bstupas?\b', r'\bcaves?\b', r'gopuram', r'dravida', r'\bnagara style', r'vesara', r'mosque', r'\bforts?\b', r'world heritage', r'basadi', r'\bgarden\b')
rule('AC', 'Art and Culture', 'Literature', 2, r'sanskrit (?:poet|literature|play|drama)', r'\bpoets?\b', r'\bplays?\b', r'\bdrama\b', r'court poet')
rule('AC', 'Art and Culture', 'Music and Dance', 4, r'\bdances?\b', r'\bmusic', r'\braga', r'bharatanatyam', r'kathak', r'kuchipudi', r'odissi', r'kathakali', r'manipuri', r'mohiniyattam', r'sattriya', r'carnatic music', r'hindustani', r'gharana', r'musical instrument', r'\bsongs?\b', r'singer')
rule('AC', 'Art and Culture', 'Painting and Sculpture', 4, r'painting', r'\bmurals?\b', r'miniature', r'kangra', r'madhubani', r'warli', r'sculpt', r'\bart form')
rule('AC', 'Art and Culture', 'Festivals', 4, r'festival', r'dasara', r'mahamastakabhisheka', r'karaga', r'kambala', r'\bonam\b', r'pongal', r'\bbihu\b', r'\bjatre?\b')
rule('AC', 'Art and Culture', 'Religion and Philosophy', 3, r'philosoph', r'advaita', r'dvaita', r'vishishtadvaita', r'shankaracharya', r'ramanujacharya', r'religio')
rule('AC', 'Art and Culture', 'Kannada Literature', 4, r'kannada (?:literature|poet|writer|novel|author|work|language)', r'\bpampa\b', r'\branna\b', r'\bponna\b', r'\bjanna\b', r'raghavanka', r'kumaravyasa', r'kuvempu', r'bendre', r'karanth', r'masti', r'v\.? ?k\.? gokak', r'girish karnad', r'ananthamurthy', r'kambar', r'vaddaradhane', r'rashtrakavi', r'basavappa shastri', r'nagachandra', r'rajaditya', r'harihara', r'muddana', r'kannada')
rule('AC', 'Art and Culture', 'Folk Arts', 5, r'yakshagana', r'dollu', r'kamsale', r'veeragase', r'bhoota? kola', r'togalu', r'\bfolk')
rule('COMP', 'Computer Knowledge', 'Computer Basics', 4, r'computer', r'\bCPU\b', r'\bRAM\b', r'\bROM\b', r'\bbytes?\b', r'\bbits?\b', r'operating system', r'keyboard', r'\bmouse\b', r'binary')
rule('COMP', 'Computer Knowledge', 'Internet and Networking', 4, r'internet', r'\bwi[- ]?fi\b', r'\bLAN\b', r'\bWAN\b', r'\bURL\b', r'\bHTTPS?\b', r'browser', r'e[- ]?mail', r'\b5G\b', r'network(?:ing)?\b', r'\bIP address')
rule('COMP', 'Computer Knowledge', 'Software', 3, r'software', r'\bMS (?:word|excel)', r'spreadsheet', r'programming', r'\bapp\b')
rule('COMP', 'Computer Knowledge', 'Hardware', 3, r'hardware', r'printer', r'monitor', r'hard disk', r'motherboard')
rule('COMP', 'Computer Knowledge', 'Cyber Security', 5, r'cyber', r'malware', r'phishing', r'\bOWASP\b', r'ransomware', r'firewall', r'hacking', r'encryption', r'computer virus', r'digital arrest')
rule('COMP', 'Computer Knowledge', 'Emerging Technology', 4, r'artificial intelligence', r'\bAI\b', r'machine learning', r'deep learning', r'blockchain', r'cloud computing', r'\bIoT\b', r'quantum comput', r'chatbot', r'large language model')
rule('SOC', 'Society', 'Social Stratification', 4, r'\bcastes?\b', r'stratification', r'social mobility', r'\bclass system')
rule('SOC', 'Society', 'Sociology Concepts', 3, r'sociolog', r'socialization', r'\bkinship', r'\bfamily\b', r'\bmarriage\b', r'social control', r'\bnorms?\b', r'values')
rule('SOC', 'Society', 'Social Issues', 3, r'child labour', r'dowry', r'domestic violence', r'human trafficking', r'drug abuse', r'social issue', r'liquor', r'narcotic', r'smuggling')
rule('SOC', 'Society', 'Women and Children', 4, r'women empowerment', r'\bgender\b', r'self[- ]help group', r'\bSHGs?\b', r'child (?:rights|marriage|welfare)', r'women and child')
rule('SOC', 'Society', 'Education', 3, r'education policy', r'\bNEP\b', r'literacy', r'right to education act', r'school education')
rule('SOC', 'Society', 'Social Justice and Welfare', 3, r'social justice', r'scheduled castes?', r'scheduled tribes?', r'backward classes', r'\breservation\b', r'differently abled', r'transgender')

# ------------------------------------------------------------------ Maths and reasoning
rule('MATH', 'Arithmetic', 'Number System', 3, r'\bdivisible\b', r'prime numbers?', r'\bLCM\b', r'\bHCF\b', r'\bremainder\b', r'unit digit', r'\bfactors?\b', r'\bnumbers? (?:is|are) added')
rule('MATH', 'Arithmetic', 'Simplification', 3, r'\bsimplify', r'square root', r'\bvalue of\b', r'what is the value')
rule('MATH', 'Arithmetic', 'Percentage', 4, r'per ?cent', r'%')
rule('MATH', 'Arithmetic', 'Profit and Loss', 5, r'\bprofit\b', r'\bloss\b', r'cost price', r'selling price', r'\bdiscount\b', r'marked price')
rule('MATH', 'Arithmetic', 'Simple and Compound Interest', 5, r'simple interest', r'compound interest', r'\binterest\b(?! group)', r'\bprincipal\b')
rule('MATH', 'Arithmetic', 'Ratio and Proportion', 4, r'\bratio\b', r'proportion')
rule('MATH', 'Arithmetic', 'Averages', 4, r'\baverage\b')
rule('MATH', 'Arithmetic', 'Ages', 5, r'\bages?\b(?: of)', r'years? (?:old|ago|hence)')
rule('MATH', 'Arithmetic', 'Time and Work', 5, r'\bin \d+ days\b', r'complete (?:a|the) work', r'\bwork alone\b', r'\bpipes?\b', r'\bcistern')
rule('MATH', 'Arithmetic', 'Time, Speed and Distance', 5, r'\bspeed\b', r'km/?h', r'\btrain\b', r'\bdistance\b', r'\bkm\b')
rule('MATH', 'Arithmetic', 'Mixtures', 5, r'mixture', r'alligation')
rule('MATH', 'Arithmetic', 'Partnership', 5, r'partnership', r'\bpartners?\b')
rule('MATH', 'Advanced', 'Algebra', 3, r'equation', r'\bx\s?[+=-]', r'quadratic', r'\bsolve\b')
rule('MATH', 'Advanced', 'Geometry and Mensuration', 4, r'\barea\b', r'perimeter', r'\bvolume\b', r'triangle', r'\bcircle\b', r'rectangle', r'radius', r'diameter', r'\bcube\b', r'cylinder', r'\bangles?\b')
rule('MATH', 'Advanced', 'Probability', 5, r'probability')
rule('MATH', 'Advanced', 'Permutation and Combination', 5, r'how many (?:different )?ways', r'arrange(?:d|ments?)? so that', r'permutation', r'combination of')
rule('MATH', 'Advanced', 'Statistics', 4, r'\bmedian\b', r'\bmode\b', r'standard deviation', r'\bmean\b')
rule('MATH', 'Advanced', 'Data Interpretation', 4, r'\btable\b', r'\bgraph\b', r'pie chart', r'bar chart')
rule('REAS', 'Verbal Reasoning', 'Series', 4, r'next (?:number|term|letter)', r'\bseries\b', r'missing (?:number|term)', r'\?\s*,', r'come next')
rule('REAS', 'Verbal Reasoning', 'Coding-Decoding', 5, r'\bcoded?\b', r'\bcode language', r'\bdecod')
rule('REAS', 'Verbal Reasoning', 'Blood Relations', 5, r"\b(?:mother|father|sister|brother|daughter|son|uncle|aunt|grandfather|grandmother|nephew|niece|husband|wife|daughter-in-law|son-in-law)'?s?\b.*\b(?:related|relation|how is)", r'pointing to', r'blood relation', r'how is .{1,40} related')
rule('REAS', 'Verbal Reasoning', 'Direction Sense', 5, r'\b(?:north|south|east|west)\b.*\b(?:walks?|turns?|travels?|facing)\b', r'\bturns? (?:left|right)', r'which direction')
rule('REAS', 'Verbal Reasoning', 'Ranking and Order', 5, r'from the (?:top|bottom|left|right)', r'\brank(?:ed)?\b', r'\bposition from')
rule('REAS', 'Verbal Reasoning', 'Seating Arrangement', 5, r'sitting', r'seated', r'\bin a row\b', r'circular table', r'facing (?:the )?(?:centre|center|north|south)')
rule('REAS', 'Verbal Reasoning', 'Puzzles', 3, r'puzzle')
rule('REAS', 'Verbal Reasoning', 'Syllogism', 5, r'syllogism', r'\ball \w+ are\b', r'\bsome \w+ are\b', r'\bno \w+ (?:is|are)\b.*conclusion')
rule('REAS', 'Verbal Reasoning', 'Analogy', 5, r'\bis to\b.*\bas\b', r'analog', r'\s::\s')
rule('REAS', 'Verbal Reasoning', 'Classification (Odd one out)', 5, r'odd one', r'does not belong', r"doesn'?t belong", r'different from the others')
rule('REAS', 'Verbal Reasoning', 'Clocks and Calendars', 5, r"o'?clock", r'\bclock\b', r'calendar', r'day of the week', r'\bleap year')
rule('REAS', 'Verbal Reasoning', 'Statement and Conclusion', 4, r'conclusions?', r'assumptions?', r'course of action', r'inference')
rule('REAS', 'Verbal Reasoning', 'Alphabet Test', 4, r'alphabet', r'english alphabet', r'letters? of the word')
rule('REAS', 'Verbal Reasoning', 'Venn Diagrams', 5, r'venn')
rule('REAS', 'Non-verbal Reasoning', 'Mirror and Water Images', 5, r'mirror image', r'water image')
rule('REAS', 'Non-verbal Reasoning', 'Counting Figures', 5, r'how many (?:triangles|squares|rectangles)', r'\bdice\b', r'\bdie\b')
rule('REAS', 'Non-verbal Reasoning', 'Pattern Completion', 4, r'figure', r'pattern')
rule('REAS', 'Verbal Reasoning', 'Puzzles', 2, r'symbols?.{0,20}(?:means?|used as)', r'\b[A-Z] [@#$%&*] [A-Z]\b')
rule('ENG', 'English Language', 'Vocabulary', 5, r'synonym', r'antonym', r'one[- ]word substitut', r'meaning of the (?:word|idiom)', r'\bidiom', r'opposite (?:meaning|word)', r'spelt', r'spelling')
rule('ENG', 'English Language', 'Grammar', 4, r'grammatical', r'\bgrammar\b', r'\btense\b', r'preposition', r'\barticles? (?:a|an|the)\b', r'passive voice', r'active voice', r'direct speech', r'indirect speech', r'part of speech')
rule('ENG', 'English Language', 'Comprehension', 4, r'passage', r'comprehension')

KAR = re.compile(r'karnataka|kannada|mysuru|mysore|bengaluru|bangalore|mangaluru|mangalore|hubballi|dharwad|belagavi|belgaum|kalaburagi|gulbarga|vijayapura|bijapur|shivamogga|shimoga|udupi|hassan|chikkamagaluru|kodagu|coorg|ballari|bellary|raichur|bidar|koppal|tumakuru|davanagere|chitradurga|uttara kannada|dakshina kannada|chamarajanagar|mandya|kolar|haveri|gadag|bagalkot|yadgir|ramanagara|chikkaballapur|vijayanagara district', re.I)
RECENT_Q = re.compile(r'\b(?:recently|in (?:the )?news|latest|newly|has been (?:appointed|selected|named|launched)|was (?:appointed|selected|named) as)\b|\b(?:2024|2025|2026)\b', re.I)
CA_TOPIC = {'GK': {'Awards and Honours': 'Awards', 'Sports': 'Sports'},
            'SCI': {'Space Technology': 'Science and Technology', 'Defence Technology': 'Defence', 'Science and Technology': 'Science and Technology'},
            'IE': 'Economy and Business', 'KE': 'Karnataka Affairs', 'WG': 'International Affairs', 'POL': 'National Affairs',
            'KH': 'Karnataka Affairs', 'KG': 'Karnataka Affairs', 'ENV': 'National Affairs', 'COMP': 'Science and Technology'}

COMPILED = [(c, s, t, w, [(lab, re.compile(p, re.I)) for lab, p in pats]) for c, s, t, w, pats in R]


def nice(m):
    s = re.sub(r'\s+', ' ', m.strip(" .,:;()-'\""))
    if not s:
        return ''
    return s if (s.isupper() and len(s) <= 8) else ' '.join(w if w.isupper() else w[:1].upper() + w[1:] for w in s.split())


def classify(text, kn_text=''):
    """Return subject code, subject, section, topic, subtopic, score."""
    t = re.sub(r'\s+', ' ', text)
    kar = bool(KAR.search(t)) or 'ಕರ್ನಾಟಕ' in kn_text
    scores = {}
    for code, sec, top, w, pats in COMPILED:
        sc, best = 0, None
        for lab, rx in pats:
            m = rx.search(t)
            if m:
                sc += w
                if best is None:
                    best = lab or nice(m.group(0))
        if sc:
            if kar and code in ('KH', 'KG', 'KE', 'KGS'):
                sc += 2
            key = (code, sec, top)
            scores[key] = (sc, best)
    # Karnataka geography: send Indian geography topics with Karnataka words to KG
    if kar:
        for (code, sec, top), (sc, best) in list(scores.items()):
            if code == 'IG' and top in KG_MAP:
                ks, kt = KG_MAP[top]
                old = scores.get(('KG', ks, kt), (0, None))
                scores[('KG', ks, kt)] = (max(old[0], sc + 1), old[1] or best)
                scores[(code, sec, top)] = (sc - 1, best)
            if code == 'IGS':
                scores[('KGS', 'Karnataka Government Schemes', 'Welfare Schemes' if top != 'Agriculture Schemes' else 'Agriculture Schemes')] = (sc + 1, best)
    if not scores:
        return 'GK', SUBJECTS['GK'], 'Static GK', 'Miscellaneous GK', 'General Awareness', 0
    (code, sec, top), (sc, best) = max(scores.items(), key=lambda kv: (kv[1][0], -list(SUBJECTS).index(kv[0][0])))
    sub = best or top
    # current affairs: a dated or "recently" question about a topical area
    if RECENT_Q.search(t.split(' Options:')[0]) and code not in ('MATH', 'REAS', 'ENG', 'KAN', 'IGS', 'KGS', 'IH', 'KH') and not (code == 'POL' and sc >= 6):
        m = CA_TOPIC.get(code)
        ca = m.get(top) if isinstance(m, dict) else m
        if ca is None and code == 'GK':
            ca = 'National Affairs' if not kar else 'Karnataka Affairs'
        if ca:
            if kar and ca == 'National Affairs':
                ca = 'Karnataka Affairs'
            return 'CA', SUBJECTS['CA'], 'Current Affairs', ca, sub, sc
    return code, SUBJECTS[code], sec, top, sub, sc
