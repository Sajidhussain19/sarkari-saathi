// Every sentence the app speaks or shows, in Hindi, Telugu and English.
export const LANGS = [
  { id: 'hi', native: 'हिंदी', hello: 'नमस्ते', speech: 'hi-IN' },
  { id: 'te', native: 'తెలుగు', hello: 'నమస్కారం', speech: 'te-IN' },
  { id: 'en', native: 'English', hello: 'Hello', speech: 'en-IN' },
]

const S = {
  pickLang: { hi: 'अपनी भाषा चुनिए', te: 'మీ భాష ఎంచుకోండి', en: 'Choose your language' },
  welcome: {
    hi: 'नमस्ते, मैं सरकारी साथी हूँ। आप किस आवेदन के लिए आए हैं? राशन आवेदन, वृद्धावस्था पेंशन, दिव्यांग पेंशन, या विधवा पेंशन। नीचे दबाइए, या बोलिए।',
    te: 'నమస్కారం, నేను సర్కారీ సాథీని. మీరు ఏ దరఖాస్తు కోసం వచ్చారు? రేషన్ దరఖాస్తు, వృద్ధాప్య పింఛను, దివ్యాంగుల పింఛను, లేదా వితంతు పింఛను. కింద నొక్కండి, లేదా చెప్పండి.',
    en: 'Hello, I am Sarkari Saathi. Which application are you here for? Ration application, old-age pension, disability pension, or widow pension. Tap one below, or just say it.',
  },
  welcomeHint: {
    hi: 'जैसे: "मुझे राशन लेना है"',
    te: 'ఉదా: "నాకు రేషన్ తీసుకోవాలి"',
    en: 'For example: "I want to collect my ration"',
  },
  intentUnknown: {
    hi: 'माफ़ कीजिए, समझ नहीं पाई। नीचे से अपना आवेदन दबाइए: राशन आवेदन, वृद्धावस्था पेंशन, दिव्यांग पेंशन, या विधवा पेंशन।',
    te: 'క్షమించండి, అర్థం కాలేదు. కింద మీ దరఖాస్తు నొక్కండి: రేషన్ దరఖాస్తు, వృద్ధాప్య పింఛను, దివ్యాంగుల పింఛను, లేదా వితంతు పింఛను.',
    en: 'Sorry, I did not get that. Tap your application below: ration application, old-age pension, disability pension, or widow pension.',
  },
  isNew: {
    hi: 'क्या यह नया पंजीकरण है? पहली बार आवेदन कर रहे हैं तो "हाँ" कहिए। अगर पहले से पेंशन मिलती है, तो "ना" कहिए।',
    te: 'ఇది కొత్త నమోదా? మొదటిసారి దరఖాస్తు చేస్తుంటే "అవును" అనండి. ఇప్పటికే పింఛను వస్తుంటే "కాదు" అనండి.',
    en: 'Is this a new registration? Say "yes" if you are applying for the first time, "no" if you already get this pension.',
  },
  consentExisting: {
    hi: 'ठीक है, आप पहले से पंजीकृत हैं। अब मैं आपका विवरण पूछूँगी: नाम, आधार और बैंक की जानकारी। यह सिर्फ़ दफ़्तर को दिखेगी, और आधार का पूरा नंबर हम नहीं रखते। क्या आप तैयार हैं?',
    te: 'సరే, మీరు ఇప్పటికే నమోదై ఉన్నారు. ఇప్పుడు మీ వివరాలు అడుగుతాను: పేరు, ఆధార్, బ్యాంక్ వివరాలు. ఇవి ఆఫీసుకు మాత్రమే కనిపిస్తాయి, పూర్తి ఆధార్ నంబర్ మేము దాచుకోము. సిద్ధమా?',
    en: 'Okay, you are already registered. Now I will ask your details: name, Aadhaar and bank details. Only the office sees them, and we never keep your full Aadhaar number. Shall we start?',
  },
  whichApp: { hi: 'आप किस आवेदन के लिए आए हैं?', te: 'మీరు ఏ దరఖాస్తు కోసం వచ్చారు?', en: 'Which application are you here for?' },
  confirmScheme: {
    hi: (s) => `आप ${s} के लिए आवेदन करना चाहती हैं, सही?`,
    te: (s) => `మీరు ${s} కోసం దరఖాస్తు చేయాలనుకుంటున్నారు, సరేనా?`,
    en: (s) => `You want to apply for ${s}, right?`,
  },
  comingSoon: {
    hi: (s) => `${s} जल्द आ रहा है। अभी मैं राशन टोकन और दिव्यांग, वृद्धावस्था, विधवा पेंशन के फ़ॉर्म भर सकती हूँ। कोई और मदद चाहिए?`,
    te: (s) => `${s} త్వరలో వస్తుంది. ప్రస్తుతం రేషన్ టోకెన్, దివ్యాంగుల, వృద్ధాప్య, వితంతు పింఛను ఫారాలు నింపగలను. ఇంకేదైనా సహాయం కావాలా?`,
    en: (s) => `${s} is coming soon. Right now I can do ration pickup tokens and the disability, old-age and widow pension forms. Anything else I can help with?`,
  },
  offerOldAge: {
    hi: 'लेकिन अगर आपकी उम्र साठ साल या उससे ज़्यादा है, तो मैं वृद्धावस्था पेंशन का फ़ॉर्म भर सकती हूँ। क्या आपकी उम्र साठ साल या ज़्यादा है?',
    te: 'కానీ మీ వయస్సు అరవై సంవత్సరాలు లేదా ఎక్కువ అయితే, వృద్ధాప్య పింఛను ఫారం నింపగలను. మీ వయస్సు అరవై లేదా ఎక్కువా?',
    en: 'But if you are sixty or older, I can fill the old-age pension form instead. Are you sixty or older?',
  },
  shareText: {
    hi: (id, url) => `मेरा सरकारी साथी आवेदन नंबर: ${id}. स्थिति देखें: ${url}`,
    te: (id, url) => `నా సర్కారీ సాథీ దరఖాస్తు నంబర్: ${id}. స్థితి చూడండి: ${url}`,
    en: (id, url) => `My Sarkari Saathi application number: ${id}. Check status: ${url}`,
  },
  eligIntro: {
    hi: 'पहले तीन छोटे सवाल, हाँ या ना में जवाब दीजिए।',
    te: 'ముందు మూడు చిన్న ప్రశ్నలు, అవును లేదా కాదు అని చెప్పండి.',
    en: 'First, three quick questions. Just answer yes or no.',
  },
  eligPass: {
    hi: 'बहुत अच्छा, आप इस पेंशन के लिए योग्य लगती हैं। अब फ़ॉर्म भरते हैं, एक-एक सवाल।',
    te: 'చాలా బాగుంది, మీరు ఈ పింఛనుకు అర్హులుగా కనిపిస్తున్నారు. ఇప్పుడు ఒక్కో ప్రశ్నగా ఫారం నింపుదాం.',
    en: 'Great, you look eligible for this pension. Now let us fill the form, one question at a time.',
  },
  eligFail: {
    hi: 'माफ़ कीजिए, अभी आप इस योजना के लिए योग्य नहीं लगतीं। दूसरी मदद के लिए "शुरू से" बटन दबाइए, या पंचायत या CSC केंद्र पर पूछिए।',
    te: 'క్షమించండి, ప్రస్తుతం మీరు ఈ పథకానికి అర్హులుగా కనిపించడం లేదు. వేరే సహాయం కోసం "మొదలు నుండి" నొక్కండి, లేదా పంచాయతీ లేదా CSC కేంద్రంలో అడగండి.',
    en: 'Sorry, you do not seem eligible for this scheme right now. Tap "Start over" for other help, or ask at the panchayat or CSC centre.',
  },
  consent: {
    hi: 'बहुत अच्छा, आप इस पेंशन के लिए योग्य लगती हैं। फ़ॉर्म के लिए मैं आपका नाम, आधार और बैंक की जानकारी पूछूँगी। यह जानकारी सिर्फ़ इसी आवेदन के लिए है, सिर्फ़ मी-सेवा या CSC केंद्र के ऑपरेटर को दिखेगी, और तीस दिन बाद मिटा दी जाएगी। आधार का पूरा नंबर हम नहीं रखते। क्या आप सहमत हैं?',
    te: 'చాలా బాగుంది, మీరు ఈ పింఛనుకు అర్హులుగా కనిపిస్తున్నారు. ఫారం కోసం మీ పేరు, ఆధార్, బ్యాంక్ వివరాలు అడుగుతాను. ఈ వివరాలు ఈ దరఖాస్తుకు మాత్రమే, మీసేవ కేంద్రం ఆపరేటర్‌కు మాత్రమే కనిపిస్తాయి, ముప్పై రోజుల తర్వాత తొలగిస్తాం. పూర్తి ఆధార్ నంబర్ మేము దాచుకోము. మీరు అంగీకరిస్తారా?',
    en: 'Great, you look eligible. For the form I will ask your name, Aadhaar and bank details. They are used only for this application, shown only to the MeeSeva or CSC operator, and deleted after thirty days. We never keep your full Aadhaar number. Do you agree?',
  },
  consentNo: {
    hi: 'कोई बात नहीं। आप सीधे मी-सेवा या CSC केंद्र जाकर भी आवेदन कर सकती हैं।',
    te: 'పరవాలేదు. మీరు నేరుగా మీసేవ కేంద్రానికి వెళ్ళి కూడా దరఖాస్తు చేయవచ్చు.',
    en: 'No problem. You can also apply directly at a MeeSeva or CSC centre.',
  },
  firstField: { hi: 'धन्यवाद। अब एक-एक सवाल।', te: 'ధన్యవాదాలు. ఇప్పుడు ఒక్కో ప్రశ్న.', en: 'Thank you. Now, one question at a time.' },
  youSaid: {
    hi: (v) => `आपने कहा: ${v}। क्या यह सही है?`,
    te: (v) => `మీరు చెప్పింది: ${v}. ఇది సరైనదేనా?`,
    en: (v) => `You said: ${v}. Is that correct?`,
  },
  askAgain: { hi: 'ठीक है, फिर से बताइए।', te: 'సరే, మళ్ళీ చెప్పండి.', en: 'Okay, please say it again.' },
  notHeard: {
    hi: 'मुझे ठीक से सुनाई नहीं दिया, क्या आप दोबारा बोल सकती हैं?',
    te: 'నాకు సరిగ్గా వినిపించలేదు, మళ్ళీ చెప్పగలరా?',
    en: 'I could not hear that clearly. Could you say it again?',
  },
  sayYesNo: { hi: 'कृपया हाँ या ना कहिए।', te: 'దయచేసి అవును లేదా కాదు అని చెప్పండి.', en: 'Please say yes or no.' },
  fallbackOffer: {
    hi: 'कोई बात नहीं, आप नीचे बटन दबाकर भी भर सकती हैं।',
    te: 'పరవాలేదు, మీరు కింద బటన్లు నొక్కి కూడా నింపవచ్చు.',
    en: 'No problem, you can also tap it in using the buttons below.',
  },
  docsIntro: {
    hi: (list) => `अब इन कागज़ों की फ़ोटो लेनी है: ${list}। कैमरा बटन दबाइए। अगर अभी नहीं हैं, तो "आगे" कहिए।`,
    te: (list) => `ఇప్పుడు ఈ పత్రాల ఫోటో తీయాలి: ${list}. కెమెరా బటన్ నొక్కండి. ఇప్పుడు లేకపోతే "ముందుకు" అనండి.`,
    en: (list) => `Now take photos of these papers: ${list}. Tap the camera button. If you do not have them now, say "next".`,
  },
  docTaken: { hi: 'फ़ोटो मिल गई।', te: 'ఫోటో వచ్చింది.', en: 'Got the photo.' },
  reviewIntro: {
    hi: 'अब मैं पूरा फ़ॉर्म पढ़कर सुनाती हूँ।',
    te: 'ఇప్పుడు ఫారం మొత్తం చదివి వినిపిస్తాను.',
    en: 'Now I will read the whole form back to you.',
  },
  reviewAsk: {
    hi: 'अगर सब ठीक है तो "ठीक है" कहिए। कुछ बदलना हो तो उसका नाम बोलिए, जैसे "नाम गलत है"।',
    te: 'అంతా సరిగ్గా ఉంటే "సరే" అనండి. ఏదైనా మార్చాలంటే దాని పేరు చెప్పండి, ఉదా: "పేరు తప్పు".',
    en: 'If everything is right, say "okay". To change something, say which one, like "name is wrong".',
  },
  submitting: { hi: 'आवेदन जमा हो रहा है…', te: 'దరఖాస్తు సమర్పిస్తున్నాం…', en: 'Submitting your application…' },
  done: {
    hi: (id) => `बधाई हो! आपका आवेदन अधिकारी की डेस्क पर भेज दिया गया है। आपका नंबर है ${id}। किसी एजेंट को पैसे मत दीजिए।`,
    te: (id) => `అభినందనలు! మీ దరఖాస్తు అధికారి డెస్క్‌కు పంపబడింది. మీ నంబర్ ${id}. ఏ ఏజెంట్‌కూ డబ్బు ఇవ్వకండి.`,
    en: (id) => `Congratulations! Your application has been sent to the officer's desk. Your number is ${id}. Do not pay any agent.`,
  },
  rationDone: {
    hi: (q, shop, when, id) => `हो गया! आपका राशन टोकन बन गया। कतार में आपका नंबर है ${q}। ${shop} पर आइए ${when}। तब तक घर पर रहिए, लाइन में खड़े होने की ज़रूरत नहीं। अपना राशन कार्ड साथ लाइए। टोकन नंबर ${id}।`,
    te: (q, shop, when, id) => `అయిపోయింది! మీ రేషన్ టోకెన్ సిద్ధం. క్యూలో మీ నంబర్ ${q}. ${shop}కి రండి: ${when}. అప్పటి వరకు ఇంట్లోనే ఉండండి, లైన్‌లో నిలబడాల్సిన అవసరం లేదు. మీ రేషన్ కార్డు తీసుకురండి. టోకెన్ నంబర్ ${id}.`,
    en: (q, shop, when, id) => `Done! Your ration token is ready. Your number in the queue is ${q}. Please come to ${shop} ${when}. Stay home until then, no need to stand in the line. Bring your ration card. Token number ${id}.`,
  },
  rationFull: {
    hi: (shop, win, id) => `माफ़ कीजिए, ${shop} पर आज के सभी समय (${win}) भर चुके हैं। कृपया कुछ समय बाद आइए। आपका आवेदन सहेज लिया गया है, टोकन नंबर ${id}।`,
    te: (shop, win, id) => `క్షమించండి, ${shop}లో ఈరోజు సమయాలన్నీ (${win}) నిండిపోయాయి. దయచేసి కొంత సమయం తర్వాత రండి. మీ దరఖాస్తు సేవ్ అయింది, టోకెన్ నంబర్ ${id}.`,
    en: (shop, win, id) => `Sorry, all of today's slots at ${shop} (${win}) are full. Please come after some time. Your application is saved, token number ${id}.`,
  },
  rationStatus: {
    hi: (q, shop, when) => `आपका राशन टोकन तैयार है। कतार में आपका नंबर ${q} है। ${shop} पर आइए ${when}।`,
    te: (q, shop, when) => `మీ రేషన్ టోకెన్ సిద్ధంగా ఉంది. క్యూలో మీ నంబర్ ${q}. ${shop}కి రండి: ${when}.`,
    en: (q, shop, when) => `Your ration token is ready. Your number in the queue is ${q}. Please come to ${shop} ${when}.`,
  },
  officeAsk: {
    hi: (name, when) => `आप किस केंद्र पर जाएँगे? सबसे नज़दीकी है ${name}, जहाँ आप ${when} आ सकते हैं। इसे चुनने के लिए "हाँ" कहिए, या नीचे कोई दूसरा केंद्र दबाइए।`,
    te: (name, when) => `మీరు ఏ కేంద్రానికి వెళ్తారు? దగ్గరిది ${name}, అక్కడికి ${when} రావచ్చు. దీన్ని ఎంచుకోవడానికి "అవును" అనండి, లేదా కింద వేరే కేంద్రం నొక్కండి.`,
    en: (name, when) => `Which centre will you visit? The nearest is ${name}, where you can come ${when}. Say "yes" to choose it, or tap another centre below.`,
  },
  officeTap: { hi: 'नीचे से कोई केंद्र दबाइए।', te: 'కింద ఒక కేంద్రం నొక్కండి.', en: 'Please tap a centre below.' },
  visit: {
    hi: (name, when) => `आपका केंद्र है ${name}। आइए ${when}। अपने असली कागज़ साथ लाइए, लाइन में खड़े होने की ज़रूरत नहीं।`,
    te: (name, when) => `మీ కేంద్రం ${name}. రండి: ${when}. మీ అసలు పత్రాలు తీసుకురండి, క్యూలో నిలబడాల్సిన అవసరం లేదు.`,
    en: (name, when) => `Your centre is ${name}. Please come ${when}. Bring your original papers; no need to stand in the queue.`,
  },
  status: {
    prepared: { hi: 'आपका आवेदन तैयार है। इसे लेकर मी-सेवा या CSC केंद्र जाइए।', te: 'మీ దరఖాస్తు సిద్ధంగా ఉంది. దీన్ని మీసేవ కేంద్రానికి తీసుకెళ్ళండి.', en: 'Your application is ready. Take it to a MeeSeva or CSC centre.' },
    submitted: { hi: 'मी-सेवा केंद्र ने आपका आवेदन सरकारी पोर्टल पर जमा कर दिया है।', te: 'మీసేవ కేంద్రం మీ దరఖాస్తును ప్రభుత్వ పోర్టల్‌లో సమర్పించింది.', en: 'The MeeSeva centre has filed your application on the government portal.' },
    verification: { hi: 'आपके आवेदन की जाँच चल रही है।', te: 'మీ దరఖాస్తు పరిశీలనలో ఉంది.', en: 'Your application is being checked.' },
    approved: { hi: 'खुशखबरी! आपकी पेंशन मंज़ूर हो गई है। पैसा सीधे आपके बैंक खाते में आएगा।', te: 'శుభవార్త! మీ పింఛను మంజూరైంది. డబ్బు నేరుగా మీ బ్యాంక్ ఖాతాలోకి వస్తుంది.', en: 'Good news! Your pension is approved. Money will come straight to your bank account.' },
    rejected: { hi: 'आपका आवेदन वापस आया है।', te: 'మీ దరఖాస్తు తిరిగి వచ్చింది.', en: 'Your application was sent back.' },
  },
  reasonPrefix: { hi: 'कारण: ', te: 'కారణం: ', en: 'Reason: ' },
  // UI labels
  ui: {
    tapToSpeak: { hi: 'बोलने के लिए दबाएँ', te: 'మాట్లాడటానికి నొక్కండి', en: 'Tap to speak' },
    listening: { hi: 'सुन रही हूँ… बोलकर बटन दबाएँ', te: 'వింటున్నాను… చెప్పాక బటన్ నొక్కండి', en: 'Listening… tap when you finish' },
    thinking: { hi: 'समझ रही हूँ…', te: 'అర్థం చేసుకుంటున్నాను…', en: 'Understanding…' },
    speaking: { hi: 'बोल रही हूँ…', te: 'మాట్లాడుతున్నాను…', en: 'Speaking…' },
    yes: { hi: 'हाँ', te: 'అవును', en: 'Yes' },
    no: { hi: 'ना', te: 'కాదు', en: 'No' },
    queueNo: { hi: 'कतार में आपका नंबर', te: 'క్యూలో మీ నంబర్', en: 'Your number in the queue' },
    stayHome: { hi: 'तब तक घर पर रहिए · राशन कार्ड साथ लाइए', te: 'అప్పటి వరకు ఇంట్లోనే ఉండండి · రేషన్ కార్డు తీసుకురండి', en: 'Stay home until then · bring your ration card' },
    chooseOffice: { hi: 'अपना केंद्र चुनिए', te: 'మీ కేంద్రం ఎంచుకోండి', en: 'Choose your centre' },
    nearest: { hi: 'सबसे नज़दीक', te: 'దగ్గరిది', en: 'Nearest' },
    comeAt: { hi: 'आने का समय', te: 'రావాల్సిన సమయం', en: 'Come at' },
    waiting: { hi: 'पहले से बुक', te: 'ఇప్పటికే బుక్', en: 'already booked' },
    yourVisit: { hi: 'आपकी विज़िट', te: 'మీ సందర్శన', en: 'Your visit' },
    bring: { hi: 'साथ लाइए', te: 'తీసుకురండి', en: 'Bring' },
    estimate: { hi: 'केंद्र की कतार से अनुमानित समय', te: 'కేంద్రం క్యూ ఆధారంగా అంచనా సమయం', en: 'Estimated from the centre’s queue' },
    next: { hi: 'आगे', te: 'ముందుకు', en: 'Next' },
    back: { hi: 'पीछे', te: 'వెనక్కి', en: 'Back' },
    repeat: { hi: 'दोबारा सुनें', te: 'మళ్ళీ వినండి', en: 'Hear again' },
    startOver: { hi: 'शुरू से', te: 'మొదలు నుండి', en: 'Start over' },
    yourForm: { hi: 'आपका फ़ॉर्म', te: 'మీ ఫారం', en: 'Your form' },
    submit: { hi: 'जमा करें', te: 'సమర్పించండి', en: 'Submit' },
    takePhoto: { hi: 'फ़ोटो लें', te: 'ఫోటో తీయండి', en: 'Take photo' },
    retake: { hi: 'दोबारा लें', te: 'మళ్ళీ తీయండి', en: 'Retake' },
    nextStep: { hi: 'अगला कदम: यह नंबर और असली कागज़ लेकर मी-सेवा / CSC केंद्र जाइए', te: 'తదుపరి: ఈ నంబర్, అసలు పత్రాలతో మీసేవ / CSC కేంద్రానికి వెళ్ళండి', en: 'Next: take this number and your original papers to a MeeSeva / CSC centre' },
    operatorScan: { hi: 'ऑपरेटर यह QR स्कैन करें', te: 'ఆపరేటర్ ఈ QR స్కాన్ చేయాలి', en: 'Operator scans this QR' },
    noAgent: { hi: 'किसी एजेंट को पैसे न दें', te: 'ఏజెంట్‌కు డబ్బు ఇవ్వకండి', en: 'Do not pay any agent' },
    downloadPdf: { hi: 'फ़ॉर्म PDF देखें', te: 'ఫారం PDF చూడండి', en: 'View form PDF' },
    shareWhatsApp: { hi: 'व्हाट्सऐप पर भेजें', te: 'వాట్సాప్‌లో పంపండి', en: 'Share on WhatsApp' },
    checkStatus: { hi: 'स्थिति जानें', te: 'స్థితి తెలుసుకోండి', en: 'Check status' },
    trackPrompt: { hi: 'पुराने आवेदन की स्थिति जानें', te: 'పాత దరఖాస్తు స్థితి', en: 'Check an earlier application' },
    typeInstead: { hi: 'लिखकर भरें', te: 'టైప్ చేసి నింపండి', en: 'Type instead' },
    ok: { hi: 'ठीक है', te: 'సరే', en: 'OK' },
    resume: { hi: 'पिछला फ़ॉर्म जारी रखें', te: 'పాత ఫారం కొనసాగించండి', en: 'Continue saved form' },
    privacy: {
      hi: 'जानकारी सिर्फ़ इसी आवेदन के लिए। आधार के सिर्फ़ आख़िरी 4 अंक रखे जाते हैं।',
      te: 'వివరాలు ఈ దరఖాస్తుకు మాత్రమే. ఆధార్ చివరి 4 అంకెలు మాత్రమే దాచుకుంటాం.',
      en: 'Used only for this application. Only the last 4 Aadhaar digits are kept.',
    },
    disclaimer: {
      hi: 'स्वतंत्र प्रोटोटाइप, सरकारी सेवा नहीं',
      te: 'స్వతంత్ర ప్రోటోటైప్, ప్రభుత్వ సేవ కాదు',
      en: 'Independent prototype, not a government service',
    },
    noMic: {
      hi: 'इस ब्राउज़र में आवाज़ पहचान उपलब्ध नहीं है। Chrome इस्तेमाल करें, या लिखकर भरें।',
      te: 'ఈ బ్రౌజర్‌లో వాయిస్ గుర్తింపు లేదు. Chrome వాడండి లేదా టైప్ చేయండి.',
      en: 'Voice input is not available in this browser. Use Chrome, or type instead.',
    },
    steps: { hi: ['ज़रूरत', 'योग्यता', 'फ़ॉर्म', 'कागज़', 'जाँच', 'तैयार'], te: ['అవసరం', 'అర్హత', 'ఫారం', 'పత్రాలు', 'సరిచూడు', 'పూర్తి'], en: ['Need', 'Eligible', 'Form', 'Papers', 'Review', 'Done'] },
  },
  errors: {
    empty: { hi: 'मुझे जवाब नहीं मिला।', te: 'నాకు సమాధానం అందలేదు.', en: 'I did not catch an answer.' },
    bad_name: { hi: 'नाम में अंक नहीं होने चाहिए।', te: 'పేరులో అంకెలు ఉండకూడదు.', en: 'A name should not have numbers.' },
    bad_age: { hi: 'उम्र अठारह से एक सौ बीस के बीच बताइए, जैसे "पचपन"।', te: 'వయస్సు 18 నుండి 120 మధ్య చెప్పండి.', en: 'Please say an age between 18 and 120, like "fifty five".' },
    bad_phone: { hi: 'मोबाइल नंबर दस अंकों का होता है और छह, सात, आठ या नौ से शुरू होता है।', te: 'మొబైల్ నంబర్ పది అంకెలు, 6, 7, 8 లేదా 9తో మొదలవుతుంది.', en: 'A mobile number has ten digits and starts with 6, 7, 8 or 9.' },
    bad_aadhaar: { hi: 'आधार नंबर बारह अंकों का होता है। चार-चार अंक रुककर बोलिए।', te: 'ఆధార్ నంబర్ పన్నెండు అంకెలు. నాలుగు నాలుగుగా చెప్పండి.', en: 'An Aadhaar number has twelve digits. Say four at a time.' },
    bad_aadhaar_start: {
      hi: 'आधार नंबर कभी शून्य या एक से शुरू नहीं होता। कार्ड देखकर फिर से बोलिए।',
      te: 'ఆధార్ నంబర్ సున్నా లేదా ఒకటితో మొదలవదు. కార్డు చూసి మళ్ళీ చెప్పండి.',
      en: 'An Aadhaar number never starts with zero or one. Please read it from the card again.',
    },
    bad_aadhaar_check: {
      hi: 'यह आधार नंबर सही नहीं लगता, शायद एक अंक गलत सुनाई दिया। कार्ड देखकर फिर से चार-चार अंक बोलिए।',
      te: 'ఈ ఆధార్ నంబర్ సరిగ్గా లేదు, ఒక అంకె తప్పుగా వినిపించి ఉండవచ్చు. కార్డు చూసి మళ్ళీ నాలుగు నాలుగుగా చెప్పండి.',
      en: 'That Aadhaar number does not look valid; one digit may have been misheard. Please read it from the card again, four digits at a time.',
    },
    below_min_age: {
      hi: 'इस पेंशन के लिए उम्र कम है। अगर उम्र गलत सुनाई दी है तो दोबारा बताइए।',
      te: 'ఈ పింఛనుకు వయస్సు తక్కువగా ఉంది. వయస్సు తప్పుగా వినిపిస్తే మళ్ళీ చెప్పండి.',
      en: 'This age is below the limit for this pension. If I heard it wrong, please say it again.',
    },
    bad_id: { hi: 'आईडी नंबर समझ नहीं आया। एक-एक अंक बोलिए, या बटन से दबाइए।', te: 'ఐడీ నంబర్ అర్థం కాలేదు. ఒక్కో అంకె చెప్పండి, లేదా బటన్లతో నొక్కండి.', en: 'I could not get the ID number. Say it one digit at a time, or type it.' },
    bad_shop: { hi: 'दुकान नंबर समझ नहीं आया। राशन कार्ड पर लिखा दुकान नंबर एक-एक अंक बोलिए।', te: 'షాపు నంబర్ అర్థం కాలేదు. రేషన్ కార్డుపై ఉన్న షాపు నంబర్ ఒక్కో అంకె చెప్పండి.', en: 'I could not get the shop number. Say the shop number on your ration card, one digit at a time.' },
    bad_card: { hi: 'राशन कार्ड नंबर पूरा नहीं आया। कार्ड देखकर एक-एक अंक बोलिए, या बटन से दबाइए।', te: 'రేషన్ కార్డు నంబర్ పూర్తిగా రాలేదు. కార్డు చూసి ఒక్కో అంకె చెప్పండి, లేదా బటన్లతో నొక్కండి.', en: 'I did not get the full ration card number. Read it from the card one digit at a time, or type it.' },
    bad_account: { hi: 'खाता नंबर नौ से अठारह अंकों का होता है। पासबुक देखकर बोलिए।', te: 'ఖాతా నంబర్ 9 నుండి 18 అంకెలు. పాస్‌బుక్ చూసి చెప్పండి.', en: 'An account number has 9 to 18 digits. Read it from your passbook.' },
    bad_ifsc: { hi: 'IFSC कोड में ग्यारह अक्षर होते हैं, जैसे एस बी आई एन ज़ीरो ज़ीरो ज़ीरो एक दो तीन चार।', te: 'IFSC కోడ్‌లో 11 అక్షరాలు ఉంటాయి, ఉదా: SBIN0001234.', en: 'An IFSC code has 11 characters, like S B I N zero zero zero one two three four.' },
    bad_date: { hi: 'तारीख, महीना और साल बताइए, जैसे "पंद्रह मार्च दो हज़ार चौबीस"।', te: 'తేదీ, నెల, సంవత్సరం చెప్పండి, ఉదా: "15 మార్చి 2024".', en: 'Please say the day, month and year, like "15 March 2024".' },
  },
}

export const t = (key, lang, ...args) => {
  const v = key.split('.').reduce((o, k) => (o ? o[k] : undefined), S)
  const x = v?.[lang] ?? v?.en
  return typeof x === 'function' ? x(...args) : x
}

const MONTHS = {
  hi: ['जनवरी', 'फ़रवरी', 'मार्च', 'अप्रैल', 'मई', 'जून', 'जुलाई', 'अगस्त', 'सितंबर', 'अक्टूबर', 'नवंबर', 'दिसंबर'],
  te: ['జనవరి', 'ఫిబ్రవరి', 'మార్చి', 'ఏప్రిల్', 'మే', 'జూన్', 'జూలై', 'ఆగస్టు', 'సెప్టెంబర్', 'అక్టోబర్', 'నవంబర్', 'డిసెంబర్'],
  en: ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'],
}

// How a value is read aloud: digits one by one in small groups, dates in words.
export function spoken(type, value, lang) {
  if (!value) return ''
  const groups = (s, n) => s.match(new RegExp(`.{1,${n}}`, 'g')).map((g) => g.split('').join(' ')).join(', ')
  if (type === 'aadhaar') return groups(value, 4)
  if (type === 'phone') return groups(value, 5)
  if (type === 'account') return groups(value, 3)
  if (type === 'card' || type === 'shop' || type === 'id') return groups(value, 4)
  if (type === 'ifsc') return value.split('').join(' ')
  if (type === 'date') {
    const [y, m, d] = value.split('-').map(Number)
    return `${d} ${MONTHS[lang][m - 1]} ${y}`
  }
  return value
}

// How a value is shown on screen (sensitive numbers masked).
export function shown(type, value, lang) {
  if (!value) return ''
  if (type === 'aadhaar') return `XXXX XXXX ${value.slice(-4)}`
  if (type === 'account') return `${'•'.repeat(Math.max(0, value.length - 4))}${value.slice(-4)}`
  if (type === 'phone') return `${value.slice(0, 5)} ${value.slice(5)}`
  if (type === 'date') return spoken(type, value, lang)
  return value
}
