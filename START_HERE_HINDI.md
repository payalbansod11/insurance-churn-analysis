# शुरुआत यहाँ से करें (Payal के लिए)

यह प्रोजेक्ट तैयार है, लेकिन इंटरव्यू में आपसे इसके हर हिस्से पर सवाल पूछे जाएँगे।
इसलिए इसे खुद चलाइए, समझिए, और Power BI डैशबोर्ड खुद बनाइए। नीचे के 6 स्टेप लगभग 1 हफ़्ते में हो जाएँगे।

## प्रोजेक्ट एक लाइन में
एक इंश्योरेंस कंपनी के ग्राहक पॉलिसी रिन्यू नहीं कर रहे थे। हमने पता लगाया कि वे क्यों छोड़ते हैं
(claim reject होना, ज़्यादा premium hike, खुली complaint, auto-debit न होना, नए ग्राहक),
और एक model बनाया जो बताता है कि आने वाले renewals में किस ग्राहक को सबसे पहले call करना है।

## स्टेप 1: अपने लैपटॉप पर चलाइए (पहला दिन)
1. Python और Jupyter install कीजिए (Anaconda सबसे आसान है)।
2. इस folder में terminal खोलकर चलाइए:
   `pip install -r requirements.txt`
3. `python sql/run_sql.py` चलाइए। सारे SQL queries के नतीजे `sql/query_results.md` में आ जाएँगे।
4. `notebooks/churn_analysis.ipynb` खोलिए और ऊपर से नीचे हर cell चलाइए।

## स्टेप 2: SQL समझिए (दूसरा-तीसरा दिन)
`sql/02_churn_analysis.sql` की हर query पढ़िए और खुद से बदलकर चलाइए। ये चीज़ें पक्की कर लीजिए:
CTE (WITH), LEFT JOIN क्यों, CASE WHEN, GROUP BY, और RANK() OVER (PARTITION BY ...)।
चाहें तो यही queries MySQL Workbench में भी चलाइए।

## स्टेप 3: Python notebook समझिए (चौथा दिन)
Data cleaning, churn की परिभाषा, time-based split, ROC-AUC, और odds ratio का मतलब समझिए।
`INTERVIEW_PREP.md` के सवाल-जवाब इसमें मदद करेंगे।

## स्टेप 4: Power BI डैशबोर्ड खुद बनाइए (पाँचवाँ-छठा दिन)
`powerbi/POWERBI_GUIDE.md` में हर स्टेप, हर DAX measure और तीनों pages का layout लिखा है।
डैशबोर्ड बनाकर हर page का screenshot `images/` folder में डालिए।

## स्टेप 5: GitHub पर डालिए
1. github.com पर account बनाइए (अगर नहीं है)।
2. नया repository बनाइए: `insurance-churn-analysis` (Public)।
3. "uploading an existing file" पर क्लिक करके यह पूरा folder upload कर दीजिए।
4. README अपने आप पहले पेज पर दिखेगा, charts के साथ।

## स्टेप 6: Resume और LinkedIn में जोड़िए
- `INTERVIEW_PREP.md` के आख़िर में resume की 3 lines तैयार हैं। GitHub link के साथ "Projects" section में डालिए।
- LinkedIn पर एक post डालिए: problem, 3 बड़ी findings, dashboard का screenshot, GitHub link।

## ज़रूरी: ईमानदारी
यह data synthetic है (Python से बनाया गया)। इंटरव्यू में साफ़ बताइए कि असली इंश्योरेंस data गोपनीय
होता है, इसलिए आपने realistic data खुद generate किया। इसे कभी किसी कंपनी का असली data या नौकरी में
किया गया काम मत बताइए।
