
# 💊 Dawa Dost – Medicine Label Reader for Elders

### Making medicine information easier to understand, one scan at a time.

## 📌 About the Project

Dawa Dost is a multilingual medicine label reader designed to help elderly people and individuals with weak eyesight or limited English literacy understand the information printed on medicine strips.

Using a smartphone, users can scan a medicine strip and access important details such as the medicine name, strength and expiry date. The extracted information is presented in their preferred language, along with voice assistance.

Our aim is to make everyday medicine information easier to read, understand and access.

## ❗ Problem Statement

Medicine strips often contain very small printed text, making it difficult for elderly people and people with weak eyesight to identify medicine names, strengths and expiry dates.

For individuals who are not comfortable with English, understanding these details can be even more challenging. This may lead to confusion when identifying medicines or checking expiry dates.

## 💡 Our Solution

Dawa Dost provides a simple, mobile-friendly platform to make medicine label information more accessible.

### How It Works

1. Open the Dawa Dost website on a smartphone.
2. Select a preferred language.
3. Capture or upload a photograph of the medicine strip.
4. Extract the printed text using OCR technology.
5. Identify important details such as medicine name, strength and expiry date.
6. Display the extracted information in the selected language.
7. Listen to the information using voice assistance.
8. Show a prominent warning if the detected expiry date has passed.

## ✨ Key Features

- 📷 **Medicine Label Scanning:** Capture or upload a medicine strip image using a phone.
- 🔍 **Medicine Information Extraction:** Identify details such as medicine name and strength.
- 📅 **Expiry Date Detection:** Extract and check the printed expiry date.
- 🌐 **Multilingual Support:** Access information in English, Hindi, Kannada, Marathi, Tamil, Telugu, Bengali, Gujarati, Malayalam and Punjabi.
- 🔊 **Voice Assistance:** Listen to the extracted information.
- ⚠️ **Expiry Warning:** Clearly highlight medicines whose detected expiry date has passed.
- 📱 **Mobile-Friendly Interface:** Simple access through a smartphone browser without installing an application.
- ♿ **Accessibility-Focused Design:** Developed with elderly users and people who find small printed text difficult to read in mind.

## 🛠️ Technology Stack

**Frontend**
- HTML
- CSS
- JavaScript
- Tesseract.js for browser-based OCR

**Backend**
- Python 3.12
- AWS Lambda

**Cloud Platform – AWS**
- AWS Amplify – Frontend hosting
- AWS Lambda – Backend processing
- Amazon Translate – Language translation
- Amazon Polly – Voice assistance
- Amazon Textract – Optional document text extraction, where configured

*The services listed above describe the project architecture. Actual usage depends on the services configured and tested in the deployed prototype.*

## 🔄 System Workflow

1. The user captures or uploads a medicine strip image through the website.
2. The frontend processes the image and extracts text using OCR.
3. The extracted text and selected language are sent to the backend through an AWS Lambda Function URL.
4. The backend processes the extracted details and checks the expiry date.
5. Translation and voice services are used to prepare the response where configured.
6. The result is displayed on the website, with voice assistance where available.

## 🚀 Live Prototype

Try Dawa Dost here:

https://staging.d2kvalzmwyxjac.amplifyapp.com/

## 💻 Source Code

GitHub Repository:

https://github.com/diyashetraddi2006/dawa-dost

## 🎯 Target Users

- Senior citizens
- People with weak eyesight
- Individuals with limited English literacy
- Family members and caregivers

## 🌍 Expected Impact

Dawa Dost aims to make medicine information more accessible to people who may otherwise struggle to read the small text printed on medicine packaging.

By combining text extraction, language support and voice assistance, the project hopes to make it easier for elderly users and caregivers to understand important medicine details.

## 📁 Project Structure

```text
dawa-dost/
│
├── README.md
│
├── frontend/
│   └── index.html
│
├── backend/
│   ├── lambda_function.py
│   └── requirements.txt
│
└── config/
    ├── lambda-settings.json
    ├── lambda-execution-policy.json
    ├── function-url-cors.json
    └── function-url-resource-policy.json
```

## 👥 Team

**Project Name:** Dawa Dost – Medicine Label Reader for Elders

**Hackathon:** Campus to Cloud Hackathon – Techfest, IIT Bombay

**Team ID:** TM-CCEABCB11C7

**Team Members:**

1. Diya Shetraddi
2. Akshay Belagali
3. Shuchii Alur
4. Akshata Ballur

---

## ⚠️ Disclaimer

Dawa Dost is an assistive information tool and does not provide medical advice. It cannot determine whether a medicine is safe to consume. OCR and expiry-date detection may sometimes produce incorrect results. Users should always verify medicine details on the original packaging and consult a pharmacist or healthcare professional if any information is unclear.
