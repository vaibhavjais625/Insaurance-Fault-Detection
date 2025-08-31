from wsgiref import simple_server
from flask import Flask, request, render_template
from flask import Response
import os
import pandas as pd
import shutil
from werkzeug.utils import secure_filename
from flask_cors import CORS, cross_origin
from prediction_Validation_Insertion import pred_validation
from trainingModel import trainModel
from training_Validation_Insertion import train_validation
import flask_monitoringdashboard as dashboard
from predictFromModel_final import prediction

os.putenv('LANG', 'en_US.UTF-8')
os.putenv('LC_ALL', 'en_US.UTF-8')

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'Prediction_Batch_files'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
CORS(app)


@app.route("/", methods=['GET'])
@cross_origin()
def home():
    return render_template('index.html')

@app.route("/predict", methods=['POST'])
@cross_origin()
def predictRouteClient():
    try:
        # Handle file upload
        if 'file' in request.files:
            file = request.files['file']
            if file.filename == '':
                return Response("No file selected")
            
            if file and file.filename.endswith('.csv'):
                filename = secure_filename(file.filename)
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                
                # Ensure upload directory exists
                os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
                
                # Save uploaded file
                file.save(filepath)
                
                # Process the uploaded file
                pred_val = pred_validation(app.config['UPLOAD_FOLDER'])
                pred_val.prediction_validation()
                
                pred = prediction(app.config['UPLOAD_FOLDER'])
                result_path = pred.predictionFromModel()
                
                # Read the predictions
                predictions_df = pd.read_csv(result_path)
                prediction_counts = predictions_df['Predictions'].value_counts().to_dict()
                total_predictions = len(predictions_df)
                preview_data = predictions_df.head(10).to_dict('records')
                
                response_data = {
                    "message": "Prediction completed successfully!",
                    "total_predictions": total_predictions,
                    "prediction_counts": prediction_counts,
                    "preview": preview_data,
                    "file_path": result_path
                }
                
                return Response(str(response_data))
        
        # Handle JSON request (existing functionality)
        elif request.json is not None:
            path = request.json['filepath']
            
            pred_val = pred_validation(path)
            pred_val.prediction_validation()
            
            pred = prediction(path)
            result_path = pred.predictionFromModel()
            
            predictions_df = pd.read_csv(result_path)
            prediction_counts = predictions_df['Predictions'].value_counts().to_dict()
            total_predictions = len(predictions_df)
            preview_data = predictions_df.head(10).to_dict('records')
            
            response_data = {
                "message": "Prediction completed successfully!",
                "total_predictions": total_predictions,
                "prediction_counts": prediction_counts,
                "preview": preview_data,
                "file_path": result_path
            }
            
            return Response(str(response_data))

    except ValueError as ve:
        return Response("Error Occurred! %s" % str(ve))
    except KeyError as ke:
        return Response("Error Occurred! %s" % str(ke))
    except Exception as e:
        return Response("Error Occurred! %s" % str(e))



@app.route("/train", methods=['POST'])
@cross_origin()
def trainRouteClient():

    try:
        if request.json['folderPath'] is not None:
            path = request.json['folderPath']
            train_valObj = train_validation(path) #object initialization

            train_valObj.train_validation()#calling the training_validation function


            trainModelObj = trainModel() #object initialization
            trainModelObj.trainingModel() #training the model for the files in the table


    except ValueError:

        return Response("Error Occurred! %s" % ValueError)

    except KeyError:

        return Response("Error Occurred! %s" % KeyError)

    except Exception as e:

        return Response("Error Occurred! %s" % e)
    return Response("Training successfull!!")

port = int(os.getenv("PORT",5001))
if __name__ == "__main__":
    app.run(port=port,debug=True)
