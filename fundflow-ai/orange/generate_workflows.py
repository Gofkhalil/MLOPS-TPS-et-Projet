"""Build Orange 2.0 workflow XML graphs with Orange's parser for structural validation."""
from pathlib import Path
from xml.etree.ElementTree import Element,SubElement,ElementTree
from orangecanvas.scheme.readwrite import parse_ows_stream
from io import BytesIO
import base64, pickle
from Orange.widgets.utils.filedialogs import RecentPath
from Orange.widgets.evaluate.owtestandscore import OWTestAndScore

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"orange/workflows";OUT.mkdir(parents=True,exist_ok=True)
W={
 "File":("Orange.widgets.data.owfile.OWFile",[ ],["Data"]),
 "Select Columns":("Orange.widgets.data.owselectcolumns.OWSelectAttributes",["Data"],["Data","Features"]),
 "Data Table":("Orange.widgets.data.owtable.OWTable",["Data"],[ ]),
 "Column Statistics":("Orange.widgets.data.owfeaturestatistics.OWFeatureStatistics",["Data"],[ ]),
 "Distributions":("Orange.widgets.visualize.owdistributions.OWDistributions",["Data"],[ ]),
 "Box Plot":("Orange.widgets.visualize.owboxplot.OWBoxPlot",["Data"],[ ]),
 "Scatter Plot":("Orange.widgets.visualize.owscatterplot.OWScatterPlot",["Data"],[ ]),
 "Test and Score":("Orange.widgets.evaluate.owtestandscore.OWTestAndScore",["Data","Test Data","Learner"],["Evaluation Results","Predictions"]),
 "Linear Regression":("Orange.widgets.model.owlinearregression.OWLinearRegression",["Data"],["Learner"]),
 "Random Forest":("Orange.widgets.model.owrandomforest.OWRandomForest",["Data"],["Learner"]),
 "Logistic Regression":("Orange.widgets.model.owlogisticregression.OWLogisticRegression",["Data"],["Learner"]),
 "Confusion Matrix":("Orange.widgets.evaluate.owconfusionmatrix.OWConfusionMatrix",["Evaluation Results"],[ ]),
 "ROC Analysis":("Orange.widgets.evaluate.owrocanalysis.OWROCAnalysis",["Evaluation Results"],[ ]),
}

def build(title,nodes,links,file_inputs,node_settings=None):
    root=Element("scheme",{"description":"Load prepared temporal CSV splits manually. Never use random cross-validation.","title":title,"version":"2.0"})
    ns=SubElement(root,"nodes")
    for i,(name,node_title) in enumerate(nodes):
        qualified,_,_=W[name]
        SubElement(ns,"node",{"id":str(i),"name":name,"position":f"({80+i*180}.0, 150.0)","project_name":"Orange3","qualified_name":qualified,"title":node_title,"version":""})
    ls=SubElement(root,"links")
    for i,(src,src_channel,dst,dst_channel) in enumerate(links):
        SubElement(ls,"link",{"enabled":"true","id":str(i),"sink_channel":dst_channel,"sink_node_id":str(dst),"source_channel":src_channel,"source_node_id":str(src)})
    SubElement(root,"annotations");SubElement(root,"thumbnail")
    props=SubElement(root,"node_properties")
    property_settings={}
    for node_id, path in file_inputs.items():
        absolute=str(path.resolve()).replace("\\","/")
        property_settings[node_id]={"source":0,"url":"","active_path":RecentPath(absolute,None,None),"recent_urls":[str(path.resolve())],"sheet_names":{},"domain_editor":{},"__version__":2}
    for node_id, settings in (node_settings or {}).items():
        property_settings[node_id] = {
            **settings,
            "resampling": OWTestAndScore.TestOnTest,
            "__version__": OWTestAndScore.settings_version,
        }
    for node_id, settings in property_settings.items():
        el=SubElement(props,"properties",{"node_id":str(node_id),"format":"pickle"})
        el.text=base64.b64encode(pickle.dumps(settings)).decode("ascii")
    data=__import__("xml.etree.ElementTree",fromlist=["tostring"]).tostring(root,encoding="utf-8",xml_declaration=True)
    parse_ows_stream(BytesIO(data))
    return data

data=ROOT/"orange/data"
workflows={
"01_data_exploration.ows":("Exploration AMMC",[("File","Historique AMMC 2016–2026"),("Select Columns","Variables financières"),("Data Table","Observations AMMC"),("Column Statistics","Statistiques de colonnes"),("Distributions","Distributions"),("Box Plot","Comparaison par catégorie"),("Scatter Plot","Relations entre variables")],[(0,"Data",1,"Data"),(1,"Data",2,"Data"),(1,"Data",3,"Data"),(1,"Data",4,"Data"),(1,"Data",5,"Data"),(1,"Data",6,"Data")],{0:data/"history.tab"}),
"02_regression.ows":("Régression chronologique OPCVM",[("File","Train temporel · cible J+7"),("File","Validation temporelle · cible J+7"),("Test and Score","Évaluation temporelle"),("Linear Regression","Régression linéaire"),("Random Forest","Random Forest")],[(0,"Data",2,"Data"),(1,"Data",2,"Test Data"),(0,"Data",3,"Data"),(0,"Data",4,"Data"),(3,"Learner",2,"Learner"),(4,"Learner",2,"Learner")],{0:data/"train_regression.tab",1:data/"validation_regression.tab"},{2:{"resampling":5}}),
"03_classification.ows":("Classification du sens des flux",[("File","Train · sortie nette"),("File","Validation · sortie nette"),("Test and Score","Comparaison de classifieurs"),("Logistic Regression","Régression logistique"),("Random Forest","Random Forest"),("Confusion Matrix","Matrice de confusion"),("ROC Analysis","Courbe ROC")],[(0,"Data",2,"Data"),(1,"Data",2,"Test Data"),(0,"Data",3,"Data"),(0,"Data",4,"Data"),(3,"Learner",2,"Learner"),(4,"Learner",2,"Learner"),(2,"Evaluation Results",5,"Evaluation Results"),(2,"Evaluation Results",6,"Evaluation Results")],{0:data/"train_direction.tab",1:data/"validation_direction.tab"},{2:{"resampling":5}}),
"04_risk_detection.ows":("Détection des sorties exceptionnelles",[("File","Train · risque exceptionnel"),("File","Validation · risque exceptionnel"),("Test and Score","Évaluation risque"),("Logistic Regression","Régression logistique"),("Random Forest","Random Forest risque"),("Confusion Matrix","Matrice de confusion"),("ROC Analysis","Courbe ROC")],[(0,"Data",2,"Data"),(1,"Data",2,"Test Data"),(0,"Data",3,"Data"),(0,"Data",4,"Data"),(3,"Learner",2,"Learner"),(4,"Learner",2,"Learner"),(2,"Evaluation Results",5,"Evaluation Results"),(2,"Evaluation Results",6,"Evaluation Results")],{0:data/"train_risk.tab",1:data/"validation_risk.tab"},{2:{"resampling":5}}),
"05_explainability.ows":("Exploration explicative",[("File","Validation · cible J+7"),("Select Columns","Cible et variables"),("Data Table","Observations validées"),("Scatter Plot","Relations locales"),("Box Plot","Erreurs par catégorie"),("Column Statistics","Statistiques descriptives")],[(0,"Data",1,"Data"),(1,"Data",2,"Data"),(1,"Data",3,"Data"),(1,"Data",4,"Data"),(1,"Data",5,"Data")],{0:data/"validation_regression.tab"})}
for name,workflow in workflows.items():
    title,nodes,links,file_inputs,*extra=workflow
    path=OUT/name;path.write_bytes(build(title,nodes,links,file_inputs,extra[0] if extra else None));print(f"VALID {path.name}: {len(nodes)} widgets, {len(links)} links, {len(file_inputs)} real AMMC inputs")
