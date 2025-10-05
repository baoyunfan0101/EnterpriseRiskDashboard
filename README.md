# Enterprise Risk Dashboard

## Description
A web application for ingesting, analyzing, and visualizing risk data related to enterprise digital transformation.

## Structure
| Section | Module | File Name | Explanation |
|:---|:---|:---|:---|
|Backend|Web|web.py|This module contains the main function to deploy the website.|
|Backend|Database|database.py|This module is to provide database operating API for Web module.Administrator can execute this script to back up databases as yet and refresh these databases.|
|Backend|Html2pdf|html2pdf.py|This module is to translate from HTML to PDF.|
|Frontend|Admin|templates/admin.html|This module will be accessed by administrator. ( <=> `/admin` <=> `url_for('admin')`)|
|Frontend|Startpage|templates/startpage.html|This module is the entrance of the model. ( <=> `/` <=> `url_for('root')`)|
|Frontend|Questionpage|templates/questionpage.html|This module is to collect the answers of q1 ~ q... ( <=> `/question` <=> `url_for('question')`)|
|Frontend|Reviewpage|templates/reviewpage.html|This module can provide a review of all questions. ( <=> `/review` <=> `url_for('review')`)|
|Frontend|Informpage|templates/informpage.html|This module is to collect the information of users. ( <=> `/inform` <=> `url_for('inform')`)|
|Frontend|Radar|templates/radar.html|This module is to demonstrate the overall result of the model by radar chart. ( <=> `/radar` <=> `url_for('radar')`)|
|Frontend|Radar - Section|templates/section.html|This module is to demonstrate the result of a section by radar chart. ( <=> `/section_<string:question_id>` <=> `url_for('section')`)|
|Frontend|Radar - Section - Section_specific|templates/section_specific.html|This module is to demonstrate the specific result of a section by table. ( <=> `/section_specific_<string:section_id>` <=> `url_for('section_specific')`)|
|Frontend|Frontend - Radar - Section - Section_percentile|templates/section_percentile.html|Evolved from section_specific. ( <=> `/section_percentile_<string:section_id>` <=> `url_for('section_percentile')`)|
|Test|Web Test|web_test.py|Deploy the website locally.|
|Data|Question|question.csv|Questionary.|
|Data|Scoring|score.csv|Criteria for scoring.|
|Database|Answer|db_answer.csv|Database for answers.|
|Database|Score|db_score.csv|Database for scores.|
|Database|Information|db_inform.csv|Database for user information (de-identified).|
