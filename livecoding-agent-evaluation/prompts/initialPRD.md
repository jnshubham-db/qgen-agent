## Problem Statement
In the livecoding agent, we are generating questions for the candidate to solve. We need to evaluate the answers provided by the candidate and give a score based on the answer.

### Solution Approach
We want to build a langgraph agent that can evaluate the answers provided by the candidate and give a score based on the answer.

#### User Flow
1. User should be able to provide two parameters:
    a. A .dbc archive file containing the candidate's answer.
    b. A rubric file containing the grading criteria.
    c. Name of the candidate.
    d. Destination directory in the workspace where the DBC will be expanded.
2. Once we receive the dbc file and rubric file. First task is to extract the notebook from the dbc file. The process of extracting the notebook from the dbc file is as follows:
    a. Sample code
    ```python
    import io
    from databricks.sdk import WorkspaceClient
    from databricks.sdk.service.workspace import ImportFormat

    # Initialize the client (ensure your environment is configured for the SDK)
    w = WorkspaceClient()

    # Destination directory in the workspace where the DBC will be expanded
    dest_dir = "/Shared/ImportedFromDBC"

    # Upload the .dbc archive and expand it into dest_dir
    with open("exported.dbc", "rb") as f:
        w.workspace.upload(
            path=dest_dir,                 # directory path in workspace
            content=io.BytesIO(f.read()),  # file-like content
            format=ImportFormat.DBC,       # DBC indicates directory archive expansion
            overwrite=True                 # overwrite existing destination if present
        )

    print(f"Uploaded and expanded DBC into: {dest_dir}")
    ```
    b. Now the destination directory will be concatenated with the name of the candidate and the destination directory will be the path of the notebook.
3. Now in the destination path, we will have 3 notebooks with the name like 01_SQL.py, 02_Python.py, 03_Spark.py, 03_Optimization.py, 03_Scala.py. First task is to map the correct notebook to correct section.
We have 4 sections: Python, SQL, Spark, Scala.
Now we need to list the objects in the destination path using https://databricks-sdk-py.readthedocs.io/en/latest/workspace/workspace/workspace.html#databricks.sdk.service.workspace.WorkspaceExt.list
Once we listed all the notebooks, we need to map the correct notebook to correct section.

4. Next step is to read the rubric file, the rubric file is present in rubric folder of root directory. The rubric file is a JSON file with the following structure:
Read the rubric file from /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agent-evaluation/rubric/set_1.json

Now each rubric file will have three sections: SQL, Spark, Python or Scala.
So either python or scala will be present. 

Now we should be having rubric for each section. Separate that out in different variables. We will need it.

5. Now we need to read each notebook and its respective rubric and pass to the langgraph agent for execution.
To read the notebook, use the following sample code:
```python
import io
import time

from databricks.sdk import WorkspaceClient
from databricks.sdk.service.workspace import ImportFormat

w = WorkspaceClient()

py_file = f"/Users/{w.current_user.me().user_name}/file-{time.time_ns()}.py"

w.workspace.upload(py_file, io.BytesIO(b"print(1)"), format=ImportFormat.AUTO)
with w.workspace.download(py_file) as f:
    content = f.read()
    assert content == b"print(1)"

w.workspace.delete(py_file)
```

Till here we have a map with notebook contents and its respective rubric.


### Second Section: Evaluation
Now we need to create a langgraph agent with DSPy signatures.
#### DSPy Signatures
We need to create 5 signatures(Sample Names, decide):
1. SQLSignature
2. PythonSignature
3. SparkSignature
4. ScalaSignature
5. JudgeSignature

First 4 signatures will be used to evaluate the answer and the last one will be used to judge the evaluation.
For first 4 signatures, the difference will be in the context in docstrings.
- SQLSignature will have the context of SQL.
- PythonSignature will have the context of Python.
- SparkSignature will have the context of Spark.
- ScalaSignature will have the context of Scala.

All 4 signatures will have the following inputs and outputs:
- #### Inputs
	- Notebook: Content to be evaluated
	- Rubric: On which the notebook needs to be evaluated.
	- Evaluation Questions: Set of questions on which we need additional data
    ["Overall feedback", "Pros/Strengths", "Cons/Weaknesses"]
    - Comments: For first time this will be empty but if the evaluation is not valid, then the comments will be filled with the comments on why the evaluation is not valid.
- #### Outputs
	- RubricResult: Array of Json structured output which will provide data like [{questionNumber:1, ObtainedPoints: 20, Comments:"On which criteria the points are awarded"}]
	- Evaluation Result: Answer for Evaluation questions. A json object.
    - Reasoning: A detailed reasoning for the evaluation.

#### Judge Signature
The judge signature will be used to judge the evaluation. It will have the following inputs and outputs:
- #### Inputs
	- RubricResult: Array of Json structured output which will provide data like [{questionNumber:1, ObtainedPoints: 20, Comments:"On which criteria the points are awarded"}]
    - Evaluation Result: Answer for Evaluation questions. A json object.
    - Notebook: Content to be evaluated
    - Rubric: On which the notebook needs to be evaluated.
	- Reasoning: A detailed reasoning for the evaluation.
- #### Outputs
	- Valid: A boolean value indicating if the evaluation is valid.
    - Comments: If not valid, the comments on why the evaluation is not valid.
If the valid is false, then based on the comments reevaluate the evaluation this loop will continue until the evaluation is valid or max 3 attempts are made.
#### Summary Signature
The summary signature will be used to summarize the evaluation. It will have the following inputs and outputs:
- #### Inputs
	- Evaluation Result: Get all the evaluation results from all signatures.
- #### Outputs
	- Summary: A summary of the evaluation.A json object for the following questions: ["Overall feedback", "Pros/Strengths", "Cons/Weaknesses"]


When creating these signatures, make the prompts as detailed as possible. With proper input and output structure defined and controlled through pydantic models.


### Final Score Calculations:
Once we receive scores from all signatures, we need to calculate the final score.
Calculation is like this:
1. In No section, candidate can get more than 100 points in total. SO we need to calculate the sum of all points received in the rubricResult.
2. For calculating the final score, we need to generate the percentage obtained and formula is:
SQL, Python, Scala have 30% weightage and Spark has 40% weightage.


At the end of this process we need to return the final json object with the following structure:
{
    "summary": {
        "Overall feedback": "Overall feedback",
        "Pros/Strengths": "Pros/Strengths",
        "Cons/Weaknesses": "Cons/Weaknesses"
    },
    "finalScore": 80,
    "rubricResult": {
        "SQL": [{
            "questionNumber": 1,
            "MaxPoints": 30,
            "ObtainedPoints": 20,
            "gradingCriteria": "On which criteria the points are awarded",
            "Comments": "Comments on why the points are awarded"
        }, {
            "questionNumber": 2,
            "MaxPoints": 30,
            "ObtainedPoints": 20,
            "gradingCriteria": "On which criteria the points are awarded",
            "Comments": "Comments on why the points are awarded"
        }, {
            "questionNumber": 3,
            "MaxPoints": 40,
            "ObtainedPoints": 20,
            "gradingCriteria": "On which criteria the points are awarded",
            "Comments": "Comments on why the points are awarded"
        }],
        "Python": [{
            "questionNumber": 1,
            "MaxPoints": 25,
            "ObtainedPoints": 20,
            "gradingCriteria": "On which criteria the points are awarded",
            "Comments": "Comments on why the points are awarded"
        }, {
            "questionNumber": 2,
            "MaxPoints": 25,
            "ObtainedPoints": 20,
            "gradingCriteria": "On which criteria the points are awarded",
            "Comments": "Comments on why the points are awarded"
        }, {
            "questionNumber": 3,
            "MaxPoints": 50,
            "ObtainedPoints": 20,
            "gradingCriteria": "On which criteria the points are awarded",
            "Comments": "On which criteria the points are awarded"
        }],
        "Spark": [{
            "questionNumber": 1,
            "MaxPoints": 25,
            "ObtainedPoints": 20,
            "gradingCriteria": "On which criteria the points are awarded",
            "Comments": "Comments on why the points are awarded"
        }, {
            "questionNumber": 2,
            "MaxPoints": 25,
            "ObtainedPoints": 20,
            "gradingCriteria": "On which criteria the points are awarded",
            "Comments": "Comments on why the points are awarded"
        }, {
            "questionNumber": 3,
            "MaxPoints": 50,
            "ObtainedPoints": 20,
            "gradingCriteria": "On which criteria the points are awarded",
            "Comments": "Comments on why the points are awarded"
        }],
        "Scala": [{
            "questionNumber": 1,
            "MaxPoints": 25,
            "ObtainedPoints": 20,
            "gradingCriteria": "On which criteria the points are awarded",
            "Comments": "Comments on why the points are awarded"
        }, {
            "questionNumber": 2,
            "MaxPoints": 25,
            "ObtainedPoints": 20,
            "gradingCriteria": "On which criteria the points are awarded",
            "Comments": "Comments on why the points are awarded"
        }, {
            "questionNumber": 3,
            "MaxPoints": 50,
            "ObtainedPoints": 20,
            "gradingCriteria": "On which criteria the points are awarded",
            "Comments": "Comments on why the points are awarded"
        }]
    }
}




Super important implementation details:
We need to follow the same structure as we have in /Users/shubham.j/Documents/CF/LiveCodingAgent/livecoding-agent
- This will act as a monorepo with evaluation agent.
- Follow same tech stack with the following
1. uv for package management.
2. DSPy for prompt engineering.
3. LangGraph for workflow management.
4. Pydantic for data validation.
5. Databricks SDK for Databricks API integration.
6. Have similar streaming architecture as we have in livecoding-agent.
7. Same level detailed prompts for DSPy signatures as we have in livecoding-agent.
8. We need a CLI entrypoint for the evaluation agent.
9. FOr all the above steps, Create a proper logical node in langgraph workflow.
10. The evaluation part should execute in parallel for all the sections followed by judgement
11. Summary will be the consolidation of all the evaluation results.