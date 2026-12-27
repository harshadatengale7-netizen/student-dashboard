"""
Complete bilingual English & Marathi (मराठी) translation dictionary and context processor.
Default language: Marathi ('mr').
Zero dependency on system GNU gettext binaries — works seamlessly on Windows.
"""
from django.conf import settings

LANG_COOKIE_NAME = 'ssc_lang'
DEFAULT_LANG = getattr(settings, 'DEFAULT_LANGUAGE', 'mr')

TRANSLATIONS = {
    # Brand & App
    'app_title': {'en': 'SSC Practice Test Dashboard', 'mr': 'दहावी सराव चाचणी डॅशबोर्ड'},
    'app_subtitle': {'en': 'Maharashtra State Board Class 10 Performance Portal', 'mr': 'महाराष्ट्र राज्य मंडळ इयत्ता १० वी प्रगती पोर्टल'},
    'app_short_title': {'en': 'SSC Portal', 'mr': 'दहावी पोर्टल'},
    'lang_en': {'en': 'English', 'mr': 'English'},
    'lang_mr': {'en': 'मराठी', 'mr': 'मराठी'},
    'switch_theme': {'en': 'Toggle Dark Mode', 'mr': 'डार्क मोड बदला'},
    'light_mode': {'en': 'Light Mode', 'mr': 'प्रकाश मोड'},
    'dark_mode': {'en': 'Dark Mode', 'mr': 'गडद मोड'},
    'footer_note': {
        'en': 'Maharashtra State Board SSC (Class 10) Practice Test Management System',
        'mr': 'महाराष्ट्र राज्य मंडळ इयत्ता १० वी (SSC) सराव चाचणी व्यवस्थापन प्रणाली',
    },

    # Navigation
    'nav_home': {'en': 'Home', 'mr': 'मुख्यपृष्ठ'},
    'nav_dashboard': {'en': 'Dashboard', 'mr': 'डॅशबोर्ड'},
    'nav_my_results': {'en': 'My Results', 'mr': 'माझे निकाल'},
    'nav_download_report': {'en': 'Download PDF Report', 'mr': 'PDF अहवाल डाउनलोड करा'},
    'nav_overview': {'en': 'School Overview', 'mr': 'शाळा आढावा'},
    'nav_students': {'en': 'Students', 'mr': 'विद्यार्थी'},
    'nav_tests': {'en': 'Practice Tests', 'mr': 'सराव चाचण्या'},
    'nav_marks_entry': {'en': 'Marks Entry', 'mr': 'गुण नोंदणी'},
    'nav_import_marks': {'en': 'Import Marks', 'mr': 'गुण आयात करा'},
    'nav_audit_log': {'en': 'Audit Trail', 'mr': 'बदल नोंद (Audit)'},
    'nav_settings': {'en': 'School Settings', 'mr': 'शाळा सेटिंग्ज'},
    'nav_change_password': {'en': 'Change Password', 'mr': 'पासवर्ड बदला'},
    'nav_logout': {'en': 'Logout', 'mr': 'बाहेर पडा'},
    'nav_student_login': {'en': 'Student Login', 'mr': 'विद्यार्थी लॉगिन'},
    'nav_teacher_login': {'en': 'Teacher Login', 'mr': 'शिक्षक लॉगिन'},
    'nav_django_admin': {'en': 'Admin Panel', 'mr': 'प्रशासन पॅनेल'},

    # Landing page
    'welcome_badge': {'en': 'Maharashtra State Board • SSC Class 10', 'mr': 'महाराष्ट्र राज्य मंडळ • इयत्ता १० वी'},
    'welcome_heading': {
        'en': 'Track Every Practice Test. Build Board Exam Confidence.',
        'mr': 'प्रत्येक सराव चाचणीची नोंद. बोर्ड परीक्षेसाठी आत्मविश्वास.',
    },
    'welcome_desc': {
        'en': 'A unified bilingual platform for students and teachers to record marks across all 9 SSC subjects, analyze progress across 6 practice tests, and download detailed result reports.',
        'mr': 'सर्व ९ SSC विषयांचे गुण नोंदवण्यासाठी, ६ सराव चाचण्यांमधील प्रगतीचे विश्लेषण करण्यासाठी आणि सविस्तर निकाल अहवाल डाउनलोड करण्यासाठी विद्यार्थी व शिक्षकांसाठी द्विभाषिक पोर्टल.',
    },
    'student_portal': {'en': 'Student Portal', 'mr': 'विद्यार्थी विभाग'},
    'student_portal_desc': {
        'en': 'Sign in with your Roll Number and Password to view your test marks, progress charts, strong & weak subjects, and PDF report.',
        'mr': 'तुमचा हजेरी क्रमांक आणि पासवर्ड वापरून लॉगिन करा. तुमचे गुण, प्रगती आलेख, मजबूत व अभ्यासाची गरज असलेले विषय आणि PDF अहवाल पहा.',
    },
    'teacher_portal': {'en': 'Teacher / Admin Portal', 'mr': 'शिक्षक / प्रशासक विभाग'},
    'teacher_portal_desc': {
        'en': 'Manage students, configure practice tests & maximum marks, enter or import marks, lock verified results, and generate class reports.',
        'mr': 'विद्यार्थ्यांचे व्यवस्थापन करा, सराव चाचण्या व कमाल गुण ठरवा, गुण भरा किंवा आयात करा, निकाल लॉक करा आणि वर्ग अहवाल तयार करा.',
    },
    'feature_1_title': {'en': '9 SSC Subjects', 'mr': '९ SSC विषय'},
    'feature_1_desc': {
        'en': 'Configurable maximum marks for Marathi, Hindi, English, Math 1 & 2, Science 1 & 2, History & Geography.',
        'mr': 'मराठी, हिंदी, इंग्रजी, गणित १ व २, विज्ञान १ व २, इतिहास आणि भूगोलसाठी बदलण्याजोगे कमाल गुण.',
    },
    'feature_2_title': {'en': '6+ Practice Tests', 'mr': '६+ सराव चाचण्या'},
    'feature_2_desc': {
        'en': 'Track all 6 pre-board practice tests and optionally configure a 7th test whenever needed.',
        'mr': 'सर्व ६ पूर्व-बोर्ड सराव चाचण्यांचा मागोवा घ्या आणि गरज भासल्यास ७ वी चाचणी देखील जोडा.',
    },
    'feature_3_title': {'en': 'Smart Analytics', 'mr': 'प्रगती विश्लेषण'},
    'feature_3_desc': {
        'en': 'Interactive Chart.js graphs, trend tracking, and encouraging subject-wise guidance for every student.',
        'mr': 'आकर्षक Chart.js आलेख, प्रगतीचा कल आणि प्रत्येक विद्यार्थ्यासाठी प्रोत्साहन देणारे विषयवार मार्गदर्शन.',
    },
    'feature_4_title': {'en': 'PDF & Excel Reports', 'mr': 'PDF व Excel अहवाल'},
    'feature_4_desc': {
        'en': 'Download Marathi/English PDF report cards with charts and export/import marks via Excel or CSV.',
        'mr': 'आलेखांसह मराठी/इंग्रजी PDF प्रगतीपत्रक डाउनलोड करा आणि Excel किंवा CSV मधून गुण आयात/निर्यात करा.',
    },
    'enter_student_portal': {'en': 'Login as Student', 'mr': 'विद्यार्थी म्हणून लॉगिन करा'},
    'enter_teacher_portal': {'en': 'Login as Teacher', 'mr': 'शिक्षक म्हणून लॉगिन करा'},
    'demo_credentials': {'en': 'Sample Login Credentials', 'mr': 'नमुना लॉगिन माहिती'},

    # Auth forms
    'roll_number': {'en': 'Roll Number', 'mr': 'हजेरी क्रमांक'},
    'username': {'en': 'Username', 'mr': 'वापरकर्ता नाव (Username)'},
    'password': {'en': 'Password', 'mr': 'पासवर्ड'},
    'academic_year': {'en': 'Academic Year', 'mr': 'शैक्षणिक वर्ष'},
    'class_name': {'en': 'Class', 'mr': 'इयत्ता'},
    'division': {'en': 'Division', 'mr': 'तुकडी'},
    'sign_in': {'en': 'Sign In', 'mr': 'लॉगिन करा'},
    'back_to_home': {'en': 'Back to Home', 'mr': 'मुख्यपृष्ठावर परत जा'},
    'student_login_subtitle': {
        'en': 'Enter your Roll Number and Password to view your personal dashboard.',
        'mr': 'तुमचा वैयक्तिक डॅशबोर्ड पाहण्यासाठी हजेरी क्रमांक आणि पासवर्ड भरा.',
    },
    'teacher_login_subtitle': {
        'en': 'Enter your Teacher/Admin username and password.',
        'mr': 'शिक्षक/प्रशासक वापरकर्ता नाव आणि पासवर्ड भरा.',
    },
    'current_password': {'en': 'Current Password', 'mr': 'सध्याचा पासवर्ड'},
    'new_password': {'en': 'New Password', 'mr': 'नवीन पासवर्ड'},
    'confirm_password': {'en': 'Confirm New Password', 'mr': 'नवीन पासवर्ड पुन्हा लिहा'},
    'change_password_title': {'en': 'Change Password', 'mr': 'पासवर्ड बदला'},
    'change_password_desc': {
        'en': 'Choose a strong password of at least 6 characters to keep your account secure.',
        'mr': 'तुमचे खाते सुरक्षित ठेवण्यासाठी किमान ६ अक्षरांचा मजबूत पासवर्ड निवडा.',
    },
    'update_password': {'en': 'Update Password', 'mr': 'पासवर्ड अद्ययावत करा'},

    # Common buttons & labels
    'save': {'en': 'Save', 'mr': 'जतन करा'},
    'save_changes': {'en': 'Save Changes', 'mr': 'बदल जतन करा'},
    'save_marks': {'en': 'Save Marks', 'mr': 'गुण जतन करा'},
    'cancel': {'en': 'Cancel', 'mr': 'रद्द करा'},
    'delete': {'en': 'Delete', 'mr': 'हटवा'},
    'edit': {'en': 'Edit', 'mr': 'संपादित करा'},
    'view': {'en': 'View', 'mr': 'पहा'},
    'view_dashboard': {'en': 'View Dashboard', 'mr': 'डॅशबोर्ड पहा'},
    'view_details': {'en': 'View Details', 'mr': 'तपशील पहा'},
    'back': {'en': 'Back', 'mr': 'मागे'},
    'search': {'en': 'Search', 'mr': 'शोधा'},
    'filter': {'en': 'Filter', 'mr': 'फिल्टर'},
    'reset': {'en': 'Reset', 'mr': 'रीसेट'},
    'all': {'en': 'All', 'mr': 'सर्व'},
    'all_divisions': {'en': 'All Divisions', 'mr': 'सर्व तुकड्या'},
    'export_excel': {'en': 'Export Excel', 'mr': 'Excel निर्यात'},
    'export_csv': {'en': 'Export CSV', 'mr': 'CSV निर्यात'},
    'export_pdf': {'en': 'Export PDF', 'mr': 'PDF डाउनलोड'},
    'download_pdf': {'en': 'Download PDF', 'mr': 'PDF डाउनलोड करा'},
    'print_report': {'en': 'Print Report', 'mr': 'अहवाल प्रिंट करा'},
    'preview_report': {'en': 'Report Preview', 'mr': 'अहवाल पूर्वदृश्य'},
    'download_template': {'en': 'Download Template', 'mr': 'नमुना फाईल डाउनलोड करा'},
    'upload_and_import': {'en': 'Upload & Import', 'mr': 'अपलोड व आयात करा'},
    'actions': {'en': 'Actions', 'mr': 'कृती'},
    'status': {'en': 'Status', 'mr': 'स्थिती'},
    'date': {'en': 'Date', 'mr': 'दिनांक'},
    'subject': {'en': 'Subject', 'mr': 'विषय'},
    'total': {'en': 'Total', 'mr': 'एकूण'},
    'max_marks': {'en': 'Max Marks', 'mr': 'कमाल गुण'},
    'passing_marks': {'en': 'Passing Marks', 'mr': 'उत्तीर्ण गुण'},
    'marks_obtained': {'en': 'Marks Obtained', 'mr': 'मिळालेले गुण'},
    'percentage': {'en': 'Percentage', 'mr': 'टक्केवारी'},
    'grade': {'en': 'Grade', 'mr': 'श्रेणी'},
    'result': {'en': 'Result', 'mr': 'निकाल'},
    'overall_average': {'en': 'Overall Average', 'mr': 'एकूण सरासरी'},
    'trend': {'en': 'Performance Trend', 'mr': 'प्रगतीचा कल'},
    'rank': {'en': 'Rank', 'mr': 'क्रमांक'},
    'yes': {'en': 'Yes', 'mr': 'होय'},
    'no': {'en': 'No', 'mr': 'नाही'},
    'none': {'en': 'None', 'mr': 'नाही'},
    'na': {'en': '—', 'mr': '—'},
    'optional': {'en': 'Optional', 'mr': 'पर्यायी'},
    'showing': {'en': 'Showing', 'mr': 'दाखवत आहे'},
    'of': {'en': 'of', 'mr': 'पैकी'},
    'previous': {'en': 'Previous', 'mr': 'मागील'},
    'next': {'en': 'Next', 'mr': 'पुढील'},
    'page': {'en': 'Page', 'mr': 'पान'},
    'no_data': {'en': 'No data available yet.', 'mr': 'अद्याप माहिती उपलब्ध नाही.'},
    'select_test': {'en': 'Select Practice Test', 'mr': 'सराव चाचणी निवडा'},
    'select_division': {'en': 'Select Division', 'mr': 'तुकडी निवडा'},
    'compare_test': {'en': 'Compare Test', 'mr': 'चाचणी तुलना'},
    'vs': {'en': 'vs', 'mr': 'विरुद्ध'},

    # Statuses
    'status_pending': {'en': 'Pending', 'mr': 'प्रलंबित'},
    'status_partial': {'en': 'In Progress', 'mr': 'अपूर्ण'},
    'status_absent': {'en': 'Absent', 'mr': 'अनुपस्थित'},
    'status_evaluated': {'en': 'Evaluated', 'mr': 'मूल्यमापित'},
    'status_ab_short': {'en': 'AB', 'mr': 'गैर'},
    'status_locked': {'en': 'Locked', 'mr': 'लॉक केलेले'},
    'status_open': {'en': 'Open', 'mr': 'उघडे'},
    'status_active': {'en': 'Active', 'mr': 'सक्रिय'},
    'pass': {'en': 'Pass', 'mr': 'उत्तीर्ण'},
    'needs_support': {'en': 'Needs Extra Support', 'mr': 'अधिक सरावाची गरज'},
    'on_track': {'en': 'On Track', 'mr': 'चांगली प्रगती'},

    # Grades
    'grade_A+': {'en': 'Distinction (A+)', 'mr': 'विशेष प्राविण्य (A+)'},
    'grade_A': {'en': 'First Class (A)', 'mr': 'प्रथम श्रेणी (A)'},
    'grade_B': {'en': 'Second Class (B)', 'mr': 'द्वितीय श्रेणी (B)'},
    'grade_C': {'en': 'Pass Class (C)', 'mr': 'उत्तीर्ण श्रेणी (C)'},
    'grade_D': {'en': 'Needs Practice (D)', 'mr': 'अधिक सराव आवश्यक (D)'},
    'grade_AB': {'en': 'Absent (AB)', 'mr': 'अनुपस्थित (AB)'},

    # Trends
    'trend_improving': {'en': 'Improving', 'mr': 'सुधारणा होत आहे'},
    'trend_steady': {'en': 'Steady', 'mr': 'स्थिर'},
    'trend_needs_attention': {'en': 'Needs Attention', 'mr': 'लक्ष देण्याची गरज'},
    'trend_insufficient': {'en': 'Insufficient Data', 'mr': 'अपुरी माहिती'},

    # Student Dashboard
    'student_dashboard_title': {'en': 'Student Performance Dashboard', 'mr': 'विद्यार्थी प्रगती डॅशबोर्ड'},
    'student_name': {'en': 'Student Name', 'mr': 'विद्यार्थ्याचे नाव'},
    'student_id': {'en': 'Student ID', 'mr': 'विद्यार्थी क्रमांक (ID)'},
    'class_and_division': {'en': 'Class & Division', 'mr': 'इयत्ता आणि तुकडी'},
    'latest_test_pct': {'en': 'Latest Test Percentage', 'mr': 'शेवटच्या चाचणीची टक्केवारी'},
    'highest_test_pct': {'en': 'Highest Test Percentage', 'mr': 'सर्वोच्च चाचणी टक्केवारी'},
    'tests_completed': {'en': 'Tests Completed', 'mr': 'पूर्ण झालेल्या चाचण्या'},
    'subject_wise_table': {'en': 'Subject-wise Performance Across Practice Tests', 'mr': 'सर्व सराव चाचण्यांमधील विषयवार गुण'},
    'test_summary_table': {'en': 'Test-wise Result Summary', 'mr': 'चाचणीनिहाय निकाल सारांश'},
    'performance_charts': {'en': 'Performance Analytics Charts', 'mr': 'प्रगती विश्लेषण आलेख'},
    'chart_overall_trend': {'en': 'Test-wise Overall Percentage', 'mr': 'चाचणीनिहाय एकूण टक्केवारी'},
    'chart_subject_avg': {'en': 'Subject-wise Marks Comparison (%)', 'mr': 'विषयवार गुणांची तुलना (%)'},
    'chart_subject_improvement': {'en': 'Subject-wise Improvement (Latest vs First Test)', 'mr': 'विषयवार सुधारणा (पहिली विरुद्ध शेवटची चाचणी)'},
    'chart_strong_weak': {'en': 'Strongest & Areas to Strengthen', 'mr': 'मजबूत व सरावाची गरज असलेले विषय'},
    'chart_test_compare': {'en': 'Individual Test Performance Comparison', 'mr': 'चाचण्यांची परस्पर तुलना'},
    'academic_insights': {'en': 'Supportive Academic Insights', 'mr': 'प्रोत्साहनपर शैक्षणिक मार्गदर्शन'},
    'most_improved_subject': {'en': 'Most Improved Subject', 'mr': 'सर्वाधिक सुधारणा झालेला विषय'},
    'highest_scoring_subject': {'en': 'Strongest Subject', 'mr': 'सर्वात मजबूत विषय'},
    'lowest_scoring_subject': {'en': 'Subject Needing Extra Practice', 'mr': 'अधिक सरावाची गरज असलेला विषय'},
    'overall_trend_label': {'en': 'Overall Progress Trend', 'mr': 'एकूण प्रगतीचा कल'},
    'last_change_label': {'en': 'Change Between Recent Tests', 'mr': 'मागील चाचण्यांतील बदल'},
    'focus_subjects_label': {'en': 'Recommended Practice Focus', 'mr': 'विशेष अभ्यासासाठी शिफारस केलेले विषय'},
    'teacher_remarks_heading': {'en': "Teacher's Remarks & Guidance", 'mr': 'शिक्षकांचे अभिप्राय व मार्गदर्शन'},
    'no_remarks_yet': {'en': 'No remarks added yet.', 'mr': 'अद्याप कोणतेही अभिप्राय नोंदवलेले नाहीत.'},
    'avg_label': {'en': 'Average', 'mr': 'सरासरी'},
    'marks_short': {'en': 'Marks', 'mr': 'गुण'},
    'change_label': {'en': 'Change', 'mr': 'बदल'},
    'test_short': {'en': 'Test', 'mr': 'चाचणी'},

    # Supportive insight messages
    'insight_trend_improving': {
        'en': 'Wonderful progress! Your consistent effort is showing steady improvement. Keep following your study plan!',
        'mr': 'छान प्रगती! तुमच्या सातत्यपूर्ण मेहनतीमुळे गुणांमध्ये सातत्याने वाढ होत आहे. असाच अभ्यास सुरू ठेवा!',
    },
    'insight_trend_steady': {
        'en': 'You are maintaining a steady level! A little extra daily revision can help push your scores even higher.',
        'mr': 'तुमची कामगिरी स्थिर आणि चांगली आहे! दररोज थोडी अधिक उजळणी केल्यास गुण आणखी वाढू शकतात.',
    },
    'insight_trend_needs_attention': {
        'en': 'Do not worry — practice tests are meant to help you learn. Focus calmly on the highlighted subjects and ask your teacher for guidance.',
        'mr': 'काळजी करू नका — सराव चाचण्या आपल्याला शिकण्यासाठी व सुधारण्यासाठी असतात. खालील विषयांवर शांतपणे लक्ष केंद्रित करा आणि शिक्षकांची मदत घ्या.',
    },
    'insight_trend_insufficient': {
        'en': 'Complete more practice tests to unlock detailed progress trends and personalized improvement tips.',
        'mr': 'सविस्तर प्रगतीचा कल आणि वैयक्तिक मार्गदर्शन पाहण्यासाठी आणखी सराव चाचण्या पूर्ण करा.',
    },
    'insight_no_weak': {
        'en': 'Great balance! You are scoring above the target in every subject. Keep revising regularly.',
        'mr': 'उत्तम समतोल! सर्व विषयांमध्ये तुमचे गुण उद्दिष्टापेक्षा जास्त आहेत. नियमित उजळणी सुरू ठेवा.',
    },
    'insight_latest_up': {
        'en': 'Up by {delta}% compared to the previous test — keep up the great momentum!',
        'mr': 'मागील चाचणीपेक्षा {delta}% वाढ — हाच वेग आणि उत्साह कायम ठेवा!',
    },
    'insight_latest_down': {
        'en': 'A slight dip of {delta}% from the previous test — reviewing mistakes calmly will help you bounce back stronger.',
        'mr': 'मागील चाचणीपेक्षा {delta}% थोडी घट — झालेल्या चुका शांतपणे तपासून पुन्हा सराव केल्यास नक्कीच सुधारणा होईल.',
    },
    'insight_latest_same': {
        'en': 'Consistent score matching the previous test — aim for a small gain in the next test!',
        'mr': 'मागील चाचणीइतकेच स्थिर गुण — पुढील चाचणीत थोडी अधिक वाढ करण्याचे ध्येय ठेवा!',
    },
    'insight_encourage_subject': {
        'en': 'Extra practice in {subject} (avg {pct}%) can significantly boost your overall SSC score.',
        'mr': '{subject} (सरासरी {pct}%) या विषयाचा थोडा अधिक सराव केल्यास तुमच्या एकूण दहावीच्या टक्केवारीत मोठी वाढ होईल.',
    },
    'insight_strong_subject': {
        'en': 'Excellent work in {subject} (avg {pct}%) — this is a strong scoring pillar for you!',
        'mr': '{subject} (सरासरी {pct}%) मध्ये तुमची कामगिरी उत्कृष्ट आहे — हा तुमचा सर्वात मजबूत विषय आहे!',
    },

    # Teacher Dashboard
    'teacher_dashboard_title': {'en': 'Teacher Performance Dashboard', 'mr': 'शिक्षक प्रगती डॅशबोर्ड'},
    'total_students': {'en': 'Total Students', 'mr': 'एकूण विद्यार्थी'},
    'total_tests_conducted': {'en': 'Total Tests Conducted', 'mr': 'घेतलेल्या एकूण चाचण्या'},
    'students_completed_results': {'en': 'Completed Results', 'mr': 'पूर्ण निकाल असलेले विद्यार्थी'},
    'class_average': {'en': 'Class Average', 'mr': 'वर्ग सरासरी'},
    'highest_scoring_student': {'en': 'Highest Scoring Student', 'mr': 'सर्वाधिक गुण मिळवणारा विद्यार्थी'},
    'students_below_target': {'en': 'Below School Target', 'mr': 'शाळेच्या उद्दिष्टापेक्षा कमी'},
    'students_improving': {'en': 'Students Improving', 'mr': 'सुधारणा करणारे विद्यार्थी'},
    'students_requiring_support': {'en': 'Requiring Support', 'mr': 'अधिक मार्गदर्शनाची गरज'},
    'target_label': {'en': 'Target', 'mr': 'उद्दिष्ट'},
    'chart_class_trend': {'en': 'Class Average Across Practice Tests', 'mr': 'सराव चाचण्यांमधील वर्ग सरासरी'},
    'chart_class_subjects': {'en': 'Subject-wise Class Average (%)', 'mr': 'विषयवार वर्ग सरासरी (%)'},
    'chart_grade_dist': {'en': 'Overall Student Performance Distribution', 'mr': 'विद्यार्थी कामगिरी वितरण'},
    'student_result_table': {'en': 'Class Result Matrix', 'mr': 'वर्ग निकाल तक्ता'},
    'search_placeholder': {'en': 'Search by roll number or student name...', 'mr': 'हजेरी क्रमांक किंवा विद्यार्थी नावाने शोधा...'},
    'sort_by': {'en': 'Sort By', 'mr': 'क्रमवारी'},
    'sort_roll_asc': {'en': 'Roll No (Low to High)', 'mr': 'हजेरी क्र. (चढता)'},
    'sort_roll_desc': {'en': 'Roll No (High to Low)', 'mr': 'हजेरी क्र. (उतरता)'},
    'sort_name_asc': {'en': 'Name (A-Z)', 'mr': 'नाव (अ-ज्ञ)'},
    'sort_avg_desc': {'en': 'Average (High to Low)', 'mr': 'सरासरी (उतरती)'},
    'sort_avg_asc': {'en': 'Average (Low to High)', 'mr': 'सरासरी (चढती)'},
    'filter_all_students': {'en': 'All Students', 'mr': 'सर्व विद्यार्थी'},
    'filter_below_target': {'en': 'Below Target', 'mr': 'उद्दिष्टापेक्षा कमी'},
    'filter_needs_support': {'en': 'Requiring Support', 'mr': 'मार्गदर्शन आवश्यक'},
    'filter_improving': {'en': 'Improving', 'mr': 'सुधारणा होत असलेले'},

    # School overview
    'school_overview_title': {'en': 'School-Level Performance Overview', 'mr': 'शाळास्तरीय प्रगती आढावा'},
    'division_comparison': {'en': 'Division-wise Comparison', 'mr': 'तुकडीनुसार तुलना'},
    'top_performers': {'en': 'Top Performers', 'mr': 'आघाडीचे विद्यार्थी'},
    'students_needing_attention': {'en': 'Students Requiring Extra Academic Support', 'mr': 'अधिक शैक्षणिक मार्गदर्शनाची गरज असलेले विद्यार्थी'},
    'test_completion_status': {'en': 'Test Completion Status', 'mr': 'चाचणी पूर्णत्वाची स्थिती'},
    'evaluated_students': {'en': 'Evaluated', 'mr': 'मूल्यमापित'},
    'partial_students': {'en': 'In Progress', 'mr': 'अपूर्ण'},
    'pending_students': {'en': 'Pending', 'mr': 'प्रलंबित'},
    'absent_students': {'en': 'Absent', 'mr': 'अनुपस्थित'},
    'students_count': {'en': 'Students', 'mr': 'विद्यार्थी'},

    # Student Management
    'students_management': {'en': 'Student Management', 'mr': 'विद्यार्थी व्यवस्थापन'},
    'add_student': {'en': 'Add Student', 'mr': 'नवीन विद्यार्थी जोडा'},
    'edit_student': {'en': 'Edit Student', 'mr': 'विद्यार्थी माहिती बदला'},
    'delete_student': {'en': 'Delete Student', 'mr': 'विद्यार्थी हटवा'},
    'confirm_delete_student': {
        'en': 'Are you sure you want to delete student {name} (Roll No: {roll})? All their test marks will also be deleted.',
        'mr': 'तुम्हाला खात्री आहे की तुम्ही विद्यार्थी {name} (हजेरी क्र.: {roll}) यांना हटवू इच्छिता? त्यांचे सर्व चाचणी गुण देखील हटवले जातील.',
    },
    'full_name_en': {'en': 'Full Name (English)', 'mr': 'पूर्ण नाव (इंग्रजी)'},
    'full_name_mr': {'en': 'Full Name (Marathi)', 'mr': 'पूर्ण नाव (मराठी)'},
    'contact_info': {'en': 'Contact Info (Optional)', 'mr': 'संपर्क क्रमांक (पर्यायी)'},
    'student_password': {'en': 'Student Login Password', 'mr': 'विद्यार्थी लॉगिन पासवर्ड'},
    'student_password_hint': {
        'en': 'Leave blank while editing to keep the existing password.',
        'mr': 'माहिती बदलताना सध्याचाच पासवर्ड ठेवायचा असल्यास रिकामे ठेवा.',
    },
    'filter_roll': {'en': 'Roll No', 'mr': 'हजेरी क्र.'},
    'filter_name': {'en': 'Student Name', 'mr': 'विद्यार्थ्याचे नाव'},
    'school_name': {'en': 'School Name', 'mr': 'शाळेचे नाव'},

    # Tests Management
    'tests_management': {'en': 'Practice Tests Management', 'mr': 'सराव चाचण्या व्यवस्थापन'},
    'add_test': {'en': 'Add Practice Test (e.g. Test 7)', 'mr': 'नवीन सराव चाचणी जोडा (उदा. चाचणी ७)'},
    'edit_test': {'en': 'Configure Test & Max Marks', 'mr': 'चाचणी व कमाल गुण सेटिंग'},
    'test_number': {'en': 'Test Number', 'mr': 'चाचणी क्रमांक'},
    'test_title_en': {'en': 'Test Title (English)', 'mr': 'चाचणीचे नाव (इंग्रजी)'},
    'test_title_mr': {'en': 'Test Title (Marathi)', 'mr': 'चाचणीचे नाव (मराठी)'},
    'exam_date': {'en': 'Exam Date', 'mr': 'परीक्षा दिनांक'},
    'is_optional_test': {'en': 'Optional / Extra Practice Test', 'mr': 'पर्यायी / अतिरिक्त सराव चाचणी'},
    'subject_max_marks_config': {'en': 'Subject-wise Maximum & Passing Marks', 'mr': 'विषयवार कमाल व उत्तीर्ण गुण रचना'},
    'lock_results': {'en': 'Lock Results', 'mr': 'निकाल लॉक करा'},
    'reopen_results': {'en': 'Reopen for Correction', 'mr': 'दुरुस्तीसाठी पुन्हा उघडा'},
    'confirm_lock': {
        'en': 'Lock this practice test after final verification? Marks cannot be edited until reopened.',
        'mr': 'अंतिम पडताळणीनंतर ही चाचणी लॉक करायची का? पुन्हा उघडेपर्यंत गुण बदलता येणार नाहीत.',
    },
    'confirm_reopen': {
        'en': 'Reopen this practice test for marks correction?',
        'mr': 'गुण दुरुस्तीसाठी ही सराव चाचणी पुन्हा उघडायची का?',
    },
    'enter_marks': {'en': 'Enter Marks', 'mr': 'गुण भरा'},
    'total_max_marks': {'en': 'Total Max Marks', 'mr': 'एकूण कमाल गुण'},
    'completion_progress': {'en': 'Completion', 'mr': 'पूर्णत्व'},
    'locked_notice': {
        'en': 'This test is locked after verification. Reopen it if you need to make corrections.',
        'mr': 'पडताळणीनंतर ही चाचणी लॉक करण्यात आली आहे. दुरुस्तीसाठी कृपया ती पुन्हा उघडा.',
    },

    # Marks Entry
    'marks_entry_title': {'en': 'Marks Entry & Verification', 'mr': 'गुण नोंदणी व पडताळणी'},
    'marks_entry_help': {
        'en': 'Leave blank for Pending (never treated as zero). Use the status toggle or type "AB" for Absent.',
        'mr': 'प्रलंबित (Pending) साठी रिकामा सोडा (तो शून्य मानला जाणार नाही). अनुपस्थित असल्यास "AB" लिहा किंवा स्थिती बदला.',
    },
    'auto_status_legend': {
        'en': 'Blank = Pending  •  AB = Absent  •  Number = Evaluated (0 to Max)',
        'mr': 'रिकामा = प्रलंबित  •  AB = अनुपस्थित  •  संख्या = मूल्यमापित (० ते कमाल गुण)',
    },
    'invalid_marks_alert': {
        'en': 'Please fix invalid marks highlighted in red before saving.',
        'mr': 'कृपया जतन करण्यापूर्वी लाल रंगात दर्शविलेले चुकीचे गुण दुरुस्त करा.',
    },

    # Import / Export
    'import_marks_title': {'en': 'Import Marks from CSV / Excel', 'mr': 'CSV / Excel मधून गुण आयात करा'},
    'import_instructions': {
        'en': 'Upload a .csv or .xlsx file matching the downloadable template. Leave a cell blank for Pending, or enter AB / ABSENT for Absent.',
        'mr': 'डाउनलोड केलेल्या नमुना फाईलप्रमाणे .csv किंवा .xlsx फाईल अपलोड करा. प्रलंबित गुणांसाठी रकाना रिकामा सोडा, किंवा अनुपस्थितीसाठी AB लिहा.',
    },
    'choose_file': {'en': 'Choose CSV / Excel File', 'mr': 'CSV / Excel फाईल निवडा'},
    'import_results_summary': {'en': 'Import Summary', 'mr': 'आयात सारांश'},
    'rows_imported': {'en': 'Records Updated', 'mr': 'अद्ययावत नोंदी'},
    'rows_errors': {'en': 'Validation Errors', 'mr': 'पडताळणी त्रुटी'},

    # Remarks
    'add_edit_remark': {'en': 'Add / Update Teacher Remark', 'mr': 'शिक्षकांचा अभिप्राय जोडा / बदला'},
    'remark_mr': {'en': 'Remark (Marathi)', 'mr': 'अभिप्राय (मराठी)'},
    'remark_en': {'en': 'Remark (English)', 'mr': 'अभिप्राय (इंग्रजी)'},
    'remark_scope': {'en': 'Applies To', 'mr': 'कोणासाठी'},
    'overall_report_remark': {'en': 'Overall Progress Report', 'mr': 'संपूर्ण प्रगती अहवाल'},
    'save_remark': {'en': 'Save Remark', 'mr': 'अभिप्राय जतन करा'},

    # Settings
    'school_settings_title': {'en': 'School & Target Settings', 'mr': 'शाळा व उद्दिष्ट सेटिंग्ज'},
    'school_name_en': {'en': 'School Name (English)', 'mr': 'शाळेचे नाव (इंग्रजी)'},
    'school_name_mr': {'en': 'School Name (Marathi)', 'mr': 'शाळेचे नाव (मराठी)'},
    'address_en': {'en': 'Address (English)', 'mr': 'पत्ता (इंग्रजी)'},
    'address_mr': {'en': 'Address (Marathi)', 'mr': 'पत्ता (मराठी)'},
    'principal_name_en': {'en': 'Principal Name (English)', 'mr': 'मुख्याध्यापकांचे नाव (इंग्रजी)'},
    'principal_name_mr': {'en': 'Principal Name (Marathi)', 'mr': 'मुख्याध्यापकांचे नाव (मराठी)'},
    'target_percentage': {'en': 'School Target Percentage (%)', 'mr': 'शाळेचे उद्दिष्ट टक्केवारी (%)'},
    'support_threshold': {'en': 'Extra Support Threshold (%)', 'mr': 'अधिक मार्गदर्शनाची मर्यादा (%)'},
    'phone': {'en': 'Phone', 'mr': 'दूरध्वनी'},
    'email': {'en': 'Email', 'mr': 'ईमेल'},

    # Audit log
    'audit_log_title': {'en': 'Marks Audit Trail', 'mr': 'गुण बदलांची नोंद (Audit Trail)'},
    'audit_log_desc': {
        'en': 'Complete history of marks entries, updates, imports, locks, and reopen actions.',
        'mr': 'गुण नोंदणी, बदल, आयात, लॉक आणि पुन्हा उघडण्याच्या सर्व कृतींची संपूर्ण नोंद.',
    },
    'action_create': {'en': 'Created', 'mr': 'नोंदवले'},
    'action_update': {'en': 'Updated', 'mr': 'बदलले'},
    'action_import': {'en': 'Imported', 'mr': 'आयात केले'},
    'action_lock': {'en': 'Locked', 'mr': 'लॉक केले'},
    'action_reopen': {'en': 'Reopened', 'mr': 'पुन्हा उघडले'},
    'action_delete': {'en': 'Deleted', 'mr': 'हटवले'},
    'changed_by': {'en': 'Changed By', 'mr': 'बदलणारे'},
    'old_value': {'en': 'Old Value', 'mr': 'जुने मूल्य'},
    'new_value': {'en': 'New Value', 'mr': 'नवीन मूल्य'},
    'note': {'en': 'Note', 'mr': 'टीप'},
    'timestamp': {'en': 'Date & Time', 'mr': 'दिनांक व वेळ'},

    # Report
    'report_title': {'en': 'SSC Practice Test Progress Report', 'mr': 'दहावी सराव चाचणी प्रगती अहवाल'},
    'class_report_title': {'en': 'Class Practice Test Result Report', 'mr': 'वर्ग सराव चाचणी निकाल अहवाल'},
    'improvement_analysis': {'en': 'Improvement Analysis', 'mr': 'सुधारणा विश्लेषण'},
    'sign_class_teacher': {'en': 'Class Teacher', 'mr': 'वर्ग शिक्षक'},
    'sign_principal': {'en': 'Principal', 'mr': 'मुख्याध्यापक'},
    'sign_parent': {'en': "Parent / Guardian", 'mr': 'पालक'},
    'generated_on': {'en': 'Generated on', 'mr': 'अहवाल दिनांक'},
    'report_school_stamp': {'en': 'School Seal', 'mr': 'शाळेचा शिक्का'},
    'test_detail_title': {'en': 'Practice Test Detailed Result', 'mr': 'सराव चाचणी सविस्तर निकाल'},

    # Flash / Error messages
    'msg_login_success': {'en': 'Welcome back! You have logged in successfully.', 'mr': 'स्वागत आहे! तुम्ही यशस्वीरीत्या लॉगिन केले आहे.'},
    'msg_login_invalid_student': {
        'en': 'Invalid roll number or password. Please check and try again.',
        'mr': 'चुकीचा हजेरी क्रमांक किंवा पासवर्ड. कृपया तपासून पुन्हा प्रयत्न करा.',
    },
    'msg_login_invalid_teacher': {
        'en': 'Invalid username or password.',
        'mr': 'चुकीचे वापरकर्ता नाव किंवा पासवर्ड.',
    },
    'msg_logged_out': {'en': 'You have been logged out securely.', 'mr': 'तुम्ही सुरक्षितपणे बाहेर पडला आहात.'},
    'msg_password_changed': {'en': 'Your password has been updated successfully.', 'mr': 'तुमचा पासवर्ड यशस्वीरीत्या बदलला आहे.'},
    'msg_student_added': {'en': 'Student added successfully.', 'mr': 'विद्यार्थ्याची नोंद यशस्वीरीत्या झाली.'},
    'msg_student_updated': {'en': 'Student details updated successfully.', 'mr': 'विद्यार्थ्याची माहिती यशस्वीरीत्या अद्ययावत झाली.'},
    'msg_student_deleted': {'en': 'Student deleted successfully.', 'mr': 'विद्यार्थी यशस्वीरीत्या हटवला गेला.'},
    'msg_duplicate_roll': {
        'en': 'A student with this roll number already exists in the selected class and academic year.',
        'mr': 'या इयत्तेत व शैक्षणिक वर्षात या हजेरी क्रमांकाचा विद्यार्थी आधीच नोंदलेला आहे.',
    },
    'msg_test_saved': {'en': 'Practice test configuration saved successfully.', 'mr': 'सराव चाचणी सेटिंग यशस्वीरीत्या जतन केले.'},
    'msg_test_locked': {'en': 'Practice test locked successfully.', 'mr': 'सराव चाचणी यशस्वीरीत्या लॉक केली गेली.'},
    'msg_test_reopened': {'en': 'Practice test reopened for corrections.', 'mr': 'दुरुस्तीसाठी सराव चाचणी पुन्हा उघडली गेली.'},
    'msg_marks_saved': {'en': 'Marks saved successfully.', 'mr': 'गुण यशस्वीरीत्या जतन केले गेले.'},
    'msg_marks_locked_error': {
        'en': 'This test is locked. Reopen it before editing marks.',
        'mr': 'ही चाचणी लॉक आहे. गुण बदलण्यापूर्वी ती पुन्हा उघडा.',
    },
    'msg_remark_saved': {'en': 'Teacher remark saved successfully.', 'mr': 'शिक्षकांचा अभिप्राय यशस्वीरीत्या जतन झाला.'},
    'msg_settings_saved': {'en': 'School settings updated successfully.', 'mr': 'शाळेची सेटिंग्ज यशस्वीरीत्या अद्ययावत झाली.'},
    'msg_import_done': {'en': 'Import completed successfully.', 'mr': 'आयात प्रक्रिया यशस्वीरीत्या पूर्ण झाली.'},
    'msg_import_invalid_file': {
        'en': 'Please upload a valid .csv or .xlsx file.',
        'mr': 'कृपया वैध .csv किंवा .xlsx फाईल अपलोड करा.',
    },
    'err_student_only': {
        'en': 'This page is only accessible to students.',
        'mr': 'हे पान फक्त विद्यार्थ्यांसाठी उपलब्ध आहे.',
    },
    'err_teacher_only': {
        'en': 'This page is only accessible to teachers/administrators.',
        'mr': 'हे पान फक्त शिक्षक/प्रशासकांसाठी उपलब्ध आहे.',
    },
    'err_negative_marks': {
        'en': 'Marks cannot be negative.',
        'mr': 'गुण ऋण (नकारात्मक) असू शकत नाहीत.',
    },
    'err_exceed_max': {
        'en': 'Marks ({val}) cannot exceed maximum ({max}).',
        'mr': 'गुण ({val}) हे कमाल गुणांपेक्षा ({max}) जास्त असू शकत नाहीत.',
    },
    'err_invalid_number': {
        'en': 'Enter a valid number or AB for absent.',
        'mr': 'कृपया योग्य संख्या किंवा अनुपस्थितीसाठी AB लिहा.',
    },
    'err_pdf_unavailable': {
        'en': 'Automatic PDF export could not run; please use the Print Report button and choose "Save as PDF".',
        'mr': 'स्वयंचलित PDF तयार करता आले नाही; कृपया "अहवाल प्रिंट करा" बटनाने "Save as PDF" निवडा.',
    },
    'lang_switched': {
        'en': 'Language changed to English.',
        'mr': 'भाषा मराठीवर बदलली आहे.',
    },

    # Real-Time Live Marks Sheet
    'nav_live_marks': {'en': 'Live Marks Sheet', 'mr': 'लाइव्ह गुण तक्ता'},
    'live_marks_title': {'en': 'Real-Time Marks Entry', 'mr': 'रिअल-टाइम गुण नोंदणी'},
    'live_marks_subtitle': {
        'en': 'Enter your name and record marks roll-number-wise (1 to 60+) with instant auto-save and live analytics.',
        'mr': 'तुमचे नाव लिहा आणि हजेरी क्रमांकानुसार (१ ते ६०+) त्वरित स्वयं-जतन व लाइव्ह विश्लेषणासह गुण भरा.',
    },
    'live_badge': {'en': 'Live Sync', 'mr': 'लाइव्ह सिंक'},
    'live_teacher_name_label': {'en': 'Teacher Name', 'mr': 'शिक्षकाचे नाव'},
    'live_teacher_name_placeholder': {'en': 'Enter your full name (e.g. Mrs. Kulkarni)', 'mr': 'तुमचे पूर्ण नाव लिहा (उदा. सौ. कुलकर्णी)'},
    'live_teacher_name_saved': {'en': 'Teacher name saved.', 'mr': 'शिक्षकाचे नाव जतन झाले.'},
    'live_teacher_name_required': {'en': 'Please enter your teacher name first.', 'mr': 'कृपया आधी तुमचे नाव लिहा.'},
    'live_update_profile': {'en': 'Also update my profile', 'mr': 'प्रोफाइलवरही अद्ययावत करा'},
    'live_subject_mode': {'en': 'Single Subject (Fast Roll Entry)', 'mr': 'एक विषय (जलद हजेरी क्रम नोंदणी)'},
    'live_all_subjects': {'en': 'All 9 Subjects', 'mr': 'सर्व ९ विषय'},
    'live_jump_roll': {'en': 'Jump / Search Roll No. or Name...', 'mr': 'हजेरी क्र. किंवा नाव शोधा...'},
    'live_saving': {'en': 'Saving...', 'mr': 'जतन होत आहे...'},
    'live_saved': {'en': 'Saved', 'mr': 'जतन झाले'},
    'live_sync_error': {'en': 'Sync error', 'mr': 'सिंक त्रुटी'},
    'live_last_synced': {'en': 'Last synced', 'mr': 'शेवटचे सिंक'},
    'live_entered_by': {'en': 'Entered By', 'mr': 'नोंदवणारे शिक्षक'},
    'live_mark_ab': {'en': 'AB', 'mr': 'गैर.'},
    'live_clear': {'en': 'Clear', 'mr': 'रिकामे'},
    'live_progress': {'en': 'Entry Progress', 'mr': 'नोंदणी प्रगती'},
    'live_highest': {'en': 'Highest', 'mr': 'कमाल'},
    'live_lowest': {'en': 'Lowest', 'mr': 'किमान'},
    'live_pass_rate': {'en': 'Pass Rate', 'mr': 'उत्तीर्ण प्रमाण'},
    'live_average': {'en': 'Average', 'mr': 'सरासरी'},
    'live_distribution': {'en': 'Live Marks Distribution', 'mr': 'लाइव्ह गुण वितरण'},
    'live_recent_activity': {'en': 'Recent Live Updates', 'mr': 'नुकतेच झालेले लाइव्ह बदल'},
    'live_no_activity': {'en': 'Changes appear here in real time as marks are entered.', 'mr': 'गुण भरताच बदल येथे त्वरित दिसतील.'},
    'live_keyboard_hint': {
        'en': 'Tip: Press Enter or ↓ to move to next roll number, ↑ for previous. Blank = Pending, AB = Absent. Click any student name to edit inline.',
        'mr': 'टीप: पुढील हजेरी क्रमांकासाठी Enter किंवा ↓, मागीलसाठी ↑ दाबा. रिकामे = प्रलंबित, AB = अनुपस्थित. विद्यार्थ्याचे नाव बदलण्यासाठी त्यावर क्लिक करा.',
    },
    'live_bulk_btn': {'en': 'Generate Roll Nos. (1–60)', 'mr': 'हजेरी क्र. तयार करा (१–६०)'},
    'live_bulk_title': {'en': 'Generate Roll-Number Students', 'mr': 'हजेरी क्रमांकानुसार विद्यार्थी तयार करा'},
    'live_bulk_desc': {
        'en': 'Safely creates missing roll numbers without deleting or changing existing students or marks.',
        'mr': 'आधीचे विद्यार्थी किंवा गुण न बदलता फक्त राहिलेले हजेरी क्रमांक सुरक्षितपणे तयार केले जातील.',
    },
    'live_start_roll': {'en': 'Start Roll No.', 'mr': 'सुरुवात क्र.'},
    'live_end_roll': {'en': 'End Roll No.', 'mr': 'शेवट क्र.'},
    'live_default_password': {'en': 'Default Student Password', 'mr': 'डिफॉल्ट विद्यार्थी पासवर्ड'},
    'live_generate_now': {'en': 'Generate Missing Students', 'mr': 'राहिलेले विद्यार्थी तयार करा'},
    'live_bulk_created_msg': {
        'en': 'Created {created} new student(s). Total active students: {total}.',
        'mr': '{created} नवीन विद्यार्थी तयार झाले. एकूण सक्रिय विद्यार्थी: {total}.',
    },
    'live_student_name_empty': {'en': 'Student name cannot be empty.', 'mr': 'विद्यार्थ्याचे नाव रिकामे असू शकत नाही.'},
    'live_switch_to_live': {'en': 'Open Real-Time Live Sheet', 'mr': 'रिअल-टाइम लाइव्ह तक्ता उघडा'},
    'live_switch_to_classic': {'en': 'Classic Bulk Form', 'mr': 'साधा गुण तक्ता'},
    'live_export_csv': {'en': 'Export Live CSV', 'mr': 'CSV डाउनलोड'},
    'live_open_portal': {'en': 'Real-Time Marks Entry (60 Students)', 'mr': 'रिअल-टाइम गुण नोंदणी (६० विद्यार्थी)'},
    'live_all_status': {'en': 'All Statuses', 'mr': 'सर्व स्थिती'},
    'live_name_hint': {'en': 'Click name to edit', 'mr': 'बदलण्यासाठी क्लिक करा'},
    'live_student_name_placeholder': {'en': 'Enter student name...', 'mr': 'विद्यार्थ्याचे नाव लिहा...'},

    # Teacher Self-Registration
    'teacher_register_title': {'en': 'Create Teacher Account', 'mr': 'नवीन शिक्षक खाते तयार करा'},
    'teacher_register_subtitle': {
        'en': 'Choose your own username and password to enter marks under your name.',
        'mr': 'तुमच्या स्वतःच्या नावाने गुण भरण्यासाठी तुमचे वापरकर्ता नाव आणि पासवर्ड ठरवा.',
    },
    'teacher_register_btn': {'en': 'Create Account & Start', 'mr': 'खाते तयार करा व सुरू करा'},
    'teacher_full_name_en': {'en': 'Teacher Full Name (English)', 'mr': 'शिक्षकाचे पूर्ण नाव (इंग्रजी)'},
    'teacher_full_name_mr': {'en': 'Teacher Full Name (Marathi, Optional)', 'mr': 'शिक्षकाचे पूर्ण नाव (मराठी, ऐच्छिक)'},
    'teacher_username_hint': {'en': 'No spaces allowed. Example: kulkarni_mam', 'mr': 'रिकामी जागा नको. उदा. kulkarni_mam'},
    'teacher_password_hint': {'en': 'Minimum 6 characters.', 'mr': 'किमान ६ अक्षरे.'},
    'new_teacher_prompt': {'en': 'New teacher? Create your own username & password', 'mr': 'नवीन शिक्षक आहात का? तुमचे स्वतःचे खाते तयार करा'},
    'already_have_account': {'en': 'Already have an account? Sign In', 'mr': 'आधीच खाते आहे का? लॉगिन करा'},
    'msg_teacher_registered': {
        'en': 'Account created successfully! Welcome to the Live Marks Sheet.',
        'mr': 'तुमचे शिक्षक खाते यशस्वीरित्या तयार झाले! लाइव्ह गुण तक्त्यात आपले स्वागत आहे.',
    },
}


def get_current_language(request):
    """Determine active language from session, cookie, user preference, or default (Marathi)."""
    lang = request.session.get('lang')
    if lang in ('mr', 'en'):
        return lang
    cookie_lang = request.COOKIES.get(LANG_COOKIE_NAME)
    if cookie_lang in ('mr', 'en'):
        return cookie_lang
    user = getattr(request, 'user', None)
    if user and user.is_authenticated:
        if hasattr(user, 'teacher_profile') and user.teacher_profile.preferred_language in ('mr', 'en'):
            return user.teacher_profile.preferred_language
        if hasattr(user, 'student_profile') and user.student_profile.preferred_language in ('mr', 'en'):
            return user.student_profile.preferred_language
    return DEFAULT_LANG


def translate(key, lang='mr', **kwargs):
    entry = TRANSLATIONS.get(key)
    if not entry:
        return key
    text = entry.get(lang) or entry.get('en') or key
    if kwargs:
        try:
            text = text.format(**kwargs)
        except (KeyError, ValueError):
            pass
    return text


def get_all_for_lang(lang='mr'):
    return {k: (v.get(lang) or v.get('en') or k) for k, v in TRANSLATIONS.items()}


def language_context(request):
    lang = get_current_language(request)
    from .models import School, AcademicYear
    school = School.objects.first()
    active_year = AcademicYear.objects.filter(is_active=True).first()
    user_role = None
    display_name = ''
    if request.user.is_authenticated:
        if hasattr(request.user, 'teacher_profile'):
            user_role = 'teacher'
            display_name = request.user.teacher_profile.get_name(lang)
        elif request.user.is_superuser:
            user_role = 'teacher'
            display_name = request.user.get_full_name() or request.user.username
        elif hasattr(request.user, 'student_profile'):
            user_role = 'student'
            display_name = request.user.student_profile.get_name(lang)
    return {
        'lang': lang,
        'is_mr': lang == 'mr',
        't': get_all_for_lang(lang),
        'school_obj': school,
        'school_display_name': school.get_name(lang) if school else translate('app_title', lang),
        'active_academic_year': active_year,
        'user_role': user_role,
        'nav_display_name': display_name,
    }
