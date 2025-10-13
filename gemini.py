from global_var import LOWER_SENSE, UPPER_SENSE, MODEL, FILE_NAME, DATASET
from google import genai
from google.genai import types
from tqdm import tqdm
from random import shuffle
import httpx
import json
import csv
import sys
import os

# Allows command line number import for URL's to process
URLS_TO_PROCESS = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 5

data_sets = ['fariza_data/ebbu_test_1000_claude_0.csv', 'fariza_data/hp_test_1000_claude_0.csv', 'fariza_data/iscx_test_1000_claude_0.csv']
file_names = ["done/responses_ebbu_1000.csv", "done/responses_hp_1000.csv", "done/responses_iscx_1000.csv"]

likely_syn = ["likely-ness", "likelihood", "likelyhood", "likelyness", "likeliness"]
subq_syn = ["sub-question", "sub question", "subquestion"]
fieldnames = ['index', 'url', 'iterations', 'prediction', 'label', 'response']

for j in tqdm(range(len(data_sets))):

    with open(data_sets[j], modhe='r', encoding="utf-8") as csv_file:
        csv_reader = csv.DictReader(csv_file)
        data_list = []
        for row in csv_reader:
            data_list.append(row)

    # The client gets the API key from the environment variable `GEMINI_API_KEY`.
    os.environ["GEMINI_API_KEY"] = "set gemini api key here"
    client = genai.Client()

    # Allows shuffling of original data if -s flag provided
    if "-s" in sys.argv:
        shuffle(data_list)

    with open(file_names[j], 'w', encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()

        for i in tqdm(range(URLS_TO_PROCESS)):
            line = data_list[i]
            tqdm.write(f"URL: {line['url']}")

            score = 50
            
            previous_response = f"""
            {line['url']}

            INSTRUCTIONS:
            Identify if given URL is phishing or benign. Do not fully solve the problem. Begin by decomposing the question into one sub-question you need to solve in order to find the final answer. Solve this only question and do not continue. You MUST provide a prediction. Answer strictly in this form:

            Sub-question: your sub-question here
            Answer: answer the sub-question in 80-100 words
            Likeliness of phishing: whole number percentage of how likely the URL is a phishing link (no other text is to be provided)
            
            Ensure a response is written every time
            """
            
            count = 0

            while LOWER_SENSE < int(score) < UPPER_SENSE:
                count += 1
                prompt = previous_response

                # Endpoint
                try:
                    response = client.models.generate_content(
                        model=MODEL,
                        config=types.GenerateContentConfig(
                            system_instruction="Act as a seasoned cybersecurity expert who has been hired by a company to scrutinise and analyse URLs for potential phishing threats. Classify each of the given URLs as phishing or legitimate."),
                        contents= prompt
                    )
                    answer = response.text
                except:
                    tqdm.write("Exception: Timeout")
                    break

                # Find what synonym is in the answer
                split_lines = answer.split('\n')
                prediction_line = -1
                for i in range(len(split_lines) - 1, -1, -1):
                    if any(syn in split_lines[i].lower() for syn in likely_syn):
                        prediction_line = i
                        break

                # if prediciton isn't provided set it to -1
                # or if more than 10 iterations have been attempted
                if prediction_line >= 0 and count < 10:
                    score = "".join([ele for ele in split_lines[prediction_line] if ele.isnumeric()])

                    if not score.isnumeric():
                        tqdm.write("Exception: No prediction provided")
                        break

                    # Do another iteration if the score is not "sure" enough
                    if LOWER_SENSE < int(score) < UPPER_SENSE:
                        previous_response += "\n"
                        previous_response += answer
                        continue
                else:
                    score = '-1'
                
                writer.writerow({'index': i, 'url': line['url'], 'iterations': count, 'prediction': score, 'label': line['label'], 'response': previous_response + "\n" + answer})
