# SNS Text Classifier

Simple ML project for classifying short social posts.

## Features
- TF-IDF
- Logistic Regression
- Multi-category text classification

## Structure
data/     sample dataset  
src/      training + inference  
models/   exported model  

## Run

pip install -r requirements.txt  
python src/train.py  

Note: If pip install fails due to network/proxy restrictions, this project was tested locally in a standard Python environment.

## Example

Input: "I love anime"  
Output: Anime
