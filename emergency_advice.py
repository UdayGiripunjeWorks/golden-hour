"""
Fixed emergency advice for Golden Hour (Stage 1).

Design rule 1: this screen uses NO AI. Every word here is written and checked
by a human, so it is always the same, always correct, and works with no internet.

Structure:  ADVICE[language][situation] -> {"title": ..., "steps": [...]}
Situations: "money_lost", "no_money", "days_ago"
"""

LANGUAGES = ["मराठी", "हिंदी", "English"]

# Text for the question screen itself.
UI_TEXT = {
    "English": {
        "app_title": "Golden Hour",
        "subtitle": "Help in the first hour after a cyber fraud",
        "question": "Did money leave your account?",
        "money_lost": "Yes, money is gone",
        "no_money": "No, no money was taken",
        "days_ago": "It happened days ago",
        "start_over": "Start over",
        "danger": "If someone is threatening you or you feel unsafe, call 112 now.",
        "disclaimer": "Golden Hour gives guidance only. It does not file complaints for you "
                      "and cannot promise that your money will come back.",
    },
    "हिंदी": {
        "app_title": "गोल्डन आवर",
        "subtitle": "साइबर धोखाधड़ी के बाद पहले घंटे में मदद",
        "question": "क्या आपके खाते से पैसे कटे हैं?",
        "money_lost": "हाँ, पैसे चले गए",
        "no_money": "नहीं, कोई पैसा नहीं गया",
        "days_ago": "यह कुछ दिन पहले हुआ",
        "start_over": "फिर से शुरू करें",
        "danger": "अगर कोई आपको धमका रहा है या आप असुरक्षित महसूस कर रहे हैं, तो अभी 112 पर कॉल करें।",
        "disclaimer": "गोल्डन आवर केवल मार्गदर्शन देता है। यह आपकी ओर से शिकायत दर्ज नहीं करता "
                      "और पैसे वापस मिलने का वादा नहीं कर सकता।",
    },
    "मराठी": {
        "app_title": "गोल्डन आवर",
        "subtitle": "सायबर फसवणुकीनंतर पहिल्या तासात मदत",
        "question": "तुमच्या खात्यातून पैसे गेले आहेत का?",
        "money_lost": "हो, पैसे गेले",
        "no_money": "नाही, पैसे गेले नाहीत",
        "days_ago": "हे काही दिवसांपूर्वी झाले",
        "start_over": "पुन्हा सुरू करा",
        "danger": "कोणी तुम्हाला धमकावत असेल किंवा तुम्हाला असुरक्षित वाटत असेल, तर लगेच 112 वर कॉल करा.",
        "disclaimer": "गोल्डन आवर फक्त मार्गदर्शन करते. ते तुमच्या वतीने तक्रार दाखल करत नाही "
                      "आणि पैसे परत मिळतील असे वचन देऊ शकत नाही.",
    },
}

ADVICE = {
    "English": {
        "money_lost": {
            "title": "Do this now: every minute counts",
            "steps": [
                "Call **1930** (National Cyber Crime Helpline) right now. Tell them the amount, "
                "the date and the transaction ID if you have it.",
                "Call your bank and ask them to block your card, UPI and account, and register a "
                "fraud complaint. Write down the complaint number.",
                "Take the bank's number only from your card, passbook or the bank's official app, "
                "never from Google.",
                "File a complaint at **cybercrime.gov.in** today.",
                "Do not delete anything: SMS, screenshots, chats, call history.",
                "Anyone who calls offering to recover your money for a fee is running a second scam.",
            ],
        },
        "no_money": {
            "title": "Good: no money lost. Stay safe.",
            "steps": [
                "Do not pay anything, and never share an OTP, PIN or password.",
                "Stop the call or chat and block the number. Police, CBI or customs never "
                "arrest anyone on a video call.",
                "Report the call or message on **Sanchar Saathi (Chakshu)** at sancharsaathi.gov.in.",
                "Keep screenshots of the messages and the scammer's number.",
                "If you already shared an OTP or card details, call your bank now and block the card.",
            ],
        },
        "days_ago": {
            "title": "It is not too late to report",
            "steps": [
                "Report it at **cybercrime.gov.in** or call **1930**. Late complaints are still registered.",
                "Tell your bank in writing and keep the acknowledgement or complaint number.",
                "Collect your evidence: bank SMS, account statement, screenshots, chats.",
                "You can also take this evidence to your nearest police station or cyber cell.",
                "Anyone who calls offering to recover your money for a fee is running a second scam.",
            ],
        },
    },
    "हिंदी": {
        "money_lost": {
            "title": "अभी यह करें, हर मिनट कीमती है",
            "steps": [
                "अभी **1930** (राष्ट्रीय साइबर क्राइम हेल्पलाइन) पर कॉल करें। राशि, तारीख और "
                "ट्रांज़ैक्शन ID (अगर हो) बताएँ।",
                "बैंक को कॉल करके कार्ड, UPI और खाता बंद करवाएँ और धोखाधड़ी की शिकायत दर्ज करवाएँ। "
                "शिकायत नंबर लिख लें।",
                "बैंक का नंबर सिर्फ़ कार्ड, पासबुक या बैंक के ऐप से लें, Google से नहीं।",
                "आज ही **cybercrime.gov.in** पर शिकायत दर्ज करें।",
                "कुछ भी डिलीट न करें: SMS, स्क्रीनशॉट, चैट, कॉल हिस्ट्री।",
                "जो कोई फ़ीस लेकर पैसे वापस दिलाने का वादा करे, वह दूसरा धोखा है।",
            ],
        },
        "no_money": {
            "title": "अच्छा है, पैसे नहीं गए। सावधान रहें।",
            "steps": [
                "कोई भुगतान न करें और OTP, PIN या पासवर्ड कभी किसी को न बताएँ।",
                "कॉल या चैट बंद करें और नंबर ब्लॉक करें। पुलिस, CBI या कस्टम्स कभी वीडियो कॉल पर "
                "गिरफ़्तारी नहीं करते।",
                "कॉल या मैसेज की शिकायत **संचार साथी (चक्षु)** पर करें: sancharsaathi.gov.in",
                "मैसेज और धोखेबाज़ के नंबर के स्क्रीनशॉट संभालकर रखें।",
                "अगर आपने OTP या कार्ड की जानकारी दे दी है, तो अभी बैंक को कॉल करके कार्ड ब्लॉक करवाएँ।",
            ],
        },
        "days_ago": {
            "title": "शिकायत करने में अभी देर नहीं हुई",
            "steps": [
                "**cybercrime.gov.in** पर शिकायत करें या **1930** पर कॉल करें। देर से की गई शिकायत भी दर्ज होती है।",
                "बैंक को लिखित में सूचित करें और पावती या शिकायत नंबर संभालकर रखें।",
                "सबूत इकट्ठा करें: बैंक SMS, खाते का स्टेटमेंट, स्क्रीनशॉट, चैट।",
                "आप ये सबूत लेकर नज़दीकी पुलिस स्टेशन या साइबर सेल भी जा सकते हैं।",
                "जो कोई फ़ीस लेकर पैसे वापस दिलाने का वादा करे, वह दूसरा धोखा है।",
            ],
        },
    },
    "मराठी": {
        "money_lost": {
            "title": "लगेच हे करा, एक-एक मिनिट महत्त्वाचा आहे",
            "steps": [
                "आत्ताच **1930** (राष्ट्रीय सायबर क्राइम हेल्पलाइन) वर कॉल करा. रक्कम, तारीख आणि "
                "ट्रान्झॅक्शन ID (असल्यास) सांगा.",
                "बँकेला कॉल करून कार्ड, UPI आणि खाते बंद करायला सांगा आणि फसवणुकीची तक्रार नोंदवा. "
                "तक्रार क्रमांक लिहून ठेवा.",
                "बँकेचा नंबर फक्त कार्ड, पासबुक किंवा बँकेच्या ॲपवरून घ्या, Google वरून नाही.",
                "आजच **cybercrime.gov.in** वर तक्रार नोंदवा.",
                "काहीही डिलीट करू नका: SMS, स्क्रीनशॉट, चॅट, कॉल हिस्ट्री.",
                "जो कोणी फी घेऊन पैसे परत मिळवून देण्याचे आश्वासन देईल, ती दुसरी फसवणूक आहे.",
            ],
        },
        "no_money": {
            "title": "छान, पैसे गेले नाहीत. सावध राहा.",
            "steps": [
                "कोणतेही पेमेंट करू नका आणि OTP, PIN किंवा पासवर्ड कधीही कोणाला सांगू नका.",
                "कॉल किंवा चॅट बंद करा आणि नंबर ब्लॉक करा. पोलीस, CBI किंवा कस्टम्स कधीही व्हिडिओ "
                "कॉलवर अटक करत नाहीत.",
                "कॉल किंवा मेसेजची तक्रार **संचार साथी (चक्षु)** वर करा: sancharsaathi.gov.in",
                "मेसेज आणि फसवणूक करणाऱ्याच्या नंबरचे स्क्रीनशॉट जपून ठेवा.",
                "तुम्ही OTP किंवा कार्डची माहिती दिली असेल, तर लगेच बँकेला कॉल करून कार्ड ब्लॉक करा.",
            ],
        },
        "days_ago": {
            "title": "तक्रार करायला अजून उशीर झालेला नाही",
            "steps": [
                "**cybercrime.gov.in** वर तक्रार करा किंवा **1930** वर कॉल करा. उशिरा केलेली तक्रारही नोंदवली जाते.",
                "बँकेला लेखी कळवा आणि पावती किंवा तक्रार क्रमांक जपून ठेवा.",
                "पुरावे गोळा करा: बँकेचे SMS, खात्याचे स्टेटमेंट, स्क्रीनशॉट, चॅट.",
                "हे पुरावे घेऊन तुम्ही जवळच्या पोलीस स्टेशन किंवा सायबर सेलमध्येही जाऊ शकता.",
                "जो कोणी फी घेऊन पैसे परत मिळवून देण्याचे आश्वासन देईल, ती दुसरी फसवणूक आहे.",
            ],
        },
    },
}
