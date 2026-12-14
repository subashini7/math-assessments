"""Shared by every student's sheets: skill keys, question and answer helpers, the
pictures, and the page layout.

Each PDF: page 1 = 10 questions in a fixed 2x5 grid with a QR code identifying the
test, a working area and a separate answer box per question. Page 2 = answer key.
The JSON spec describes questions, accepted answers, skills and the exact
answer/working regions so the photo can be cropped and marked.

A student's own questions are in students/<name>/sheets.py, which starts with
`from sheetlib import *`. make_tests.py turns them into PDFs.
"""
from decimal import Decimal as D
from fractions import Fraction as F
import json, sys

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.lib import colors
from reportlab.graphics.barcode import qr
from reportlab.graphics.shapes import Drawing
from reportlab.graphics import renderPDF

import hashlib, io, math, re

import pictures
from pictures import *


def fingerprint(spec):
    printed = [spec["title"]] + [[q["number"], q["text"], q["regions"]]
                                 for q in spec["questions"]]
    if spec.get("student"):
        printed.append(spec["student"])     # two children's Test A must not be confused
    return hashlib.sha1(json.dumps(printed, sort_keys=True).encode()).hexdigest()[:8]

def usd(x):
    return f"${D(x).quantize(D('0.01'))}"

def dec(x):
    return format(D(x).normalize(), "f")

# Skill references (Learning Commons learning component IDs, CCSS codes)
SK = {
    "sub":  ("Subtract multi-digit decimals", "6.NS.B.3", ["a58918aa-f725-5a4c-a902-decd4a759336"]),
    "mul":  ("Multiply multi-digit decimals", "6.NS.B.3", ["e14eddf0-cf6b-5692-ab30-81f5995f4754"]),
    "add":  ("Add multi-digit decimals", "6.NS.B.3", ["d04b3e78-76db-568d-aeb2-b575eeac1664"]),
    "divw": ("Divide a decimal by a whole number", "6.NS.B.3", ["0c3f03b8-3989-5489-aa86-b9a63953e545"]),
    "whole": ("Find the whole given a part and the percent", "6.RP.A.3.c", ["e6525dd8-5e57-5c8a-abee-57f64d1c9eb4"]),
    "pct":  ("Solve multi-step percent problems", "7.RP.A.3", ["fda5f0e0-0366-5113-931b-3d9930bdfb5a"]),
    # A change-from-$10 problem multiplies, adds and subtracts, so it is evidence
    # about all three real-world components rather than one.
    "money": ("Multi-step money problem with decimals", "7.NS.A.3",
              ["29a9858d-11e0-5445-9b49-f5eb46ce5341",
               "1bff6614-a6c0-5ee1-84a5-0da4f870a38f",
               "39612eaf-3eed-57be-96d2-4ac4abda7d59"]),
    "eqn":  ("Write and solve an equation from a word problem", "7.EE.B.4",
             ["108e49e3-c3ca-58ed-a70d-95086aa90c52", "ffdefe1f-e62c-5137-89c4-ef901293bfe8"]),

    # Grade 5, one entry per major domain: OA, NBT, NF, MD, G. These are the
    # prerequisites the graph keeps surfacing as never tested, so tests C and D
    # exist to put a floor under the grade 6-7 work rather than to stretch it.
    "g5paren": ("Evaluate expressions with parentheses", "5.OA.A.1",
                ["9355ee95-a7a5-5a41-89e1-8ffaef80af0b"]),   # not nested
    "g5cmp":   ("Compare decimals to thousandths", "5.NBT.A.3",
                ["b9d27304-5ca2-57b9-968d-e5c946985513"]),
    "g5mulw":  ("Multiply multi-digit whole numbers", "5.NBT.B.5",
                ["c944c44a-afc2-5b4c-8e61-a4a8332496e0"]),
    "g5divw":  ("Divide with two-digit divisors", "5.NBT.B.6",
                ["e8d8c43a-3608-51dd-86ad-db49bcafef64",
                 "05283aa2-d294-5f59-93ee-ac361e3a10f7"]),
    "g5decadd": ("Add decimals to hundredths", "5.NBT.B.7",
                 ["425dce77-599d-5912-9e92-0802ec13cb68"]),
    "g5decsub": ("Subtract decimals to hundredths", "5.NBT.B.7",
                 ["445dd0dd-00aa-5fef-879e-58f62fd1b8db"]),
    "g5fadd":  ("Add fractions with unlike denominators", "5.NF.A.1",
                ["d022d8d2-37f6-5ce9-bb02-e000d731aba0"]),
    "g5fsub":  ("Subtract fractions with unlike denominators", "5.NF.A.1",
                ["089c550e-f3a4-5ea2-959a-34e267c3e374"]),
    "g5fmul":  ("Multiply a fraction by a fraction", "5.NF.B.4",
                ["4aeee2dd-3e67-5d7e-b843-39650a018660"]),
    "g5fdiv":  ("Divide with unit fractions", "5.NF.B.7",
                ["bfa79064-fe1e-5430-81de-c4155d27d0b4"]),
    "g5conv":  ("Convert measurement units", "5.MD.A.1",
                ["783e04ae-9b0c-5680-9b1a-7084998118c9"]),   # larger -> smaller
    "g5vol":   ("Find volume by multiplying edge lengths", "5.MD.C.5",
                ["f6cc98df-8d45-5acc-868f-9fd3fa9f58e5"]),   # real-world
    # Tests E and F: one entry per previously untested grade-5 component, so the
    # record can tell which PART of each standard the evidence covers.
    "g5paren_nest": ("Evaluate expressions with nested parentheses", "5.OA.A.1",
                     ["79506838-311e-5599-a93e-a9d03c0d80ab"]),
    "g5mul33": ("Multiply 3-digit by 3-digit whole numbers", "5.NBT.B.5",
                ["f71f6845-7313-58e0-888a-58cd23fb6266"]),
    "g5mul24": ("Multiply 2-digit by 4-digit whole numbers", "5.NBT.B.5",
                ["39c3502c-ceeb-583a-aad8-de683defa923"]),
    "g5mul34": ("Multiply 3-digit by 4-digit whole numbers", "5.NBT.B.5",
                ["39865eff-a84f-5354-b603-13ad5b99dd9f"]),
    "g5decmul": ("Multiply decimals to hundredths", "5.NBT.B.7",
                 ["486045b7-a4dd-591f-a78e-3669cc0a8352"]),
    "g5decdiv": ("Divide decimals to hundredths", "5.NBT.B.7",
                 ["90b36ead-9116-53a0-9331-c9dd7cb6b4c1"]),
    "g5mixadd": ("Add mixed numbers with unlike denominators", "5.NF.A.1",
                 ["d2565c2d-3930-54d3-864e-e532fd65cf6c"]),
    "g5mixsub": ("Subtract mixed numbers with unlike denominators", "5.NF.A.1",
                 ["3f8f80e7-a5c3-56e5-bf2d-90c5bb5f4f08"]),
    "g5conv_up": ("Convert from a smaller unit to a larger unit", "5.MD.A.1",
                  ["0c81b764-6a02-55dc-b60e-2d7d9806599a"]),
    "g5conv_multi": ("Use conversions in a multi-step problem", "5.MD.A.1",
                     ["0013fbee-3e76-500f-9978-42aa1a65f105"]),
    "g5vol_math": ("Volume in a mathematical problem", "5.MD.C.5",
                   ["96b4f4dc-dcd9-5aba-9cb0-97c1d5b77cab"]),
    "g5coord_origin": ("Identify the origin", "5.G.A.1",
                       ["7e59ad79-91b7-53a7-98ec-c85624c7fc75"]),
    "g5coord_x": ("Interpret the x-coordinate as horizontal distance", "5.G.A.1",
                  ["9a9aba52-8867-53e9-b129-9bdb51a5442b"]),
    "g5coord_y": ("Interpret the y-coordinate as vertical distance", "5.G.A.1",
                  ["ccfcad8c-5c0e-5b3e-8c98-78b149ecdd97"]),
    "g5coord_plot": ("Plot a point from an ordered pair", "5.G.A.1",
                     ["9f6772f5-1115-58c8-b53d-b5f26ccd0c9d"]),
    "g5coord": ("Name a point on the coordinate plane", "5.G.A.1",
                ["cf895e10-7702-59bb-9bc6-11e262f4c2f6",
                 "d94abe72-3f88-5c8f-9fd5-40a0bd9471ec"]),
    # Test G: from `skills.py --plan` - failures, their prerequisites, the
    # untested place-value standards, and two grade 6/7 readiness checks.
    "g5vol_add": ("Volume of two boxes joined together", "5.MD.C.5",
                  ["f6cc98df-8d45-5acc-868f-9fd3fa9f58e5"]),
    "g6div": ("Divide a 4-digit number by a 2-digit number", "6.NS.B.2",
              ["019a93e7-1877-5e9b-b4b3-476f201fccc8",
               "fa745fbb-4e7c-54e0-aa3d-a89ab5e9cbe3"]),
    "g5pv10": ("A digit is worth 10 times the place to its right", "5.NBT.A.1",
               ["ba0b5da7-336a-54af-bc1d-c4fbceb2df62"]),
    "g5pow10": ("Divide a decimal by a power of 10", "5.NBT.A.2",
                ["14c9562d-c985-5d98-8fe5-a8551e0a20ff",
                 "39c782cc-8c89-5974-98b8-a3158125e227"]),
    "g5round": ("Round a decimal to the nearest hundredth", "5.NBT.A.4",
                ["6a3040b7-8da5-55ab-8b46-29194e8d5143"]),
    "g6eqn": ("Solve x + p = q with fractions", "6.EE.B.7",
              ["1981017a-4fca-5f84-9294-9441faf647db"]),
    "g7rat": ("Add rational numbers using properties of operations", "7.NS.A.1.d",
              ["685131ac-6579-5a09-b675-995525838be5"]),
    # Test H: the next picks down the same plan, with Test G's standards set aside.
    "g5fasdiv": ("A fraction as division in a sharing problem", "5.NF.B.3",
                 ["35bc1efc-c989-50af-b620-a7bd77f2f808",
                  "26645597-c6a9-5497-b3a2-63f304ab1de1"]),
    "g5scale": ("Multiplication as scaling", "5.NF.B.5",
                ["18ed149f-cd3e-5125-a81b-506b27e3af1f"]),
    "g5fword_sub": ("Fraction subtraction word problem", "5.NF.A.2",
                    ["ed662f1f-210b-5895-8841-60c021a792c2"]),
    "g6expr": ("Write an expression with a variable for a real-world problem", "6.EE.B.6",
               ["60a51673-b0e6-57d6-840c-64a3c5b61cc0"]),
    "g6tri": ("Area of a triangle in a real-world problem", "6.G.A.1",
              ["ae975d69-8c4a-580b-aba0-7d9089b3393b"]),
    "g7ratmul": ("Multiply rational numbers using properties of operations", "7.NS.A.2.c",
                 ["54a463dd-df6b-5ace-afb5-b3b179799e8e"]),
    # Tests I and J: the plan after G and H were marked, then the next picks.
    "g5fmulword": ("Fraction times a mixed number in a real-world problem", "5.NF.B.6",
                   ["354638aa-87ee-5083-91a8-817370e282d6"]),
    "g5expr": ("Write a numerical expression with grouping symbols", "5.OA.A.2",
               ["4f28828c-0dd5-5c91-9f0c-8044d2b44890"]),
    "g6eqn_px": ("Solve px = q", "6.EE.B.7",
                 ["e50eda80-7ed8-5b93-8d57-6608093cea34"]),
    "g6ratio": ("Ratio reasoning in a real-world problem", "6.RP.A.3",
                ["5b9cd29a-a10c-5d41-af27-9d632630c4db"]),
    "g7prop": ("Recognize a proportional relationship", "7.RP.A.2",
               ["b02c3de8-7535-5bfc-8e3f-8437bc32a140"]),
    "g5pow10_mul": ("Multiply a decimal by a power of 10", "5.NBT.A.2",
                    ["14c9562d-c985-5d98-8fe5-a8551e0a20ff",
                     "53dba7fb-c548-5f5b-88cd-e657ec2114d7"]),
    "g5fword_add": ("Fraction addition word problem", "5.NF.A.2",
                    ["4b749054-84a9-5279-bb7c-9ac485005421"]),
    "g5coord_move": ("Interpret both coordinates as moves from the origin", "5.G.A.1",
                     ["cf895e10-7702-59bb-9bc6-11e262f4c2f6"]),
    # Tests K and L.
    "divd": ("Divide multi-digit decimals", "6.NS.B.3", ["3b40f296-3bd8-5986-b5a4-52cb04f8c7eb"]),
    "g6expr_var": ("Use a variable for an unknown number in an expression", "6.EE.B.6",
                   ["12b69651-752f-5e48-b838-0c669df35b64"]),
    "g6pct_of": ("Find a percent of a quantity", "6.RP.A.3.c", ["c75962da-9a8e-53a7-81cc-b46d56f5100e"]),
    "g6quad": ("Area of a quadrilateral", "6.G.A.1", ["0d09acef-0351-5d6e-8d35-ec2a950c1cf5"]),
    "g5pv10th": ("A digit is worth 1/10 of the place to its left", "5.NBT.A.1",
                 ["051034c9-6867-50df-81ba-8a5dc6629e8e"]),
    # Test M: the standards that need a picture. Each key names only the
    # components a written answer can show - reading a line plot, not making
    # one; reading a grid, not plotting on it - so the record does not claim
    # the drawing skills were tested.
    "g5volunit": ("Volume is measured in cubic units", "5.MD.C.3",
                  ["b39daa6d-6ef9-5322-9331-d38a806b52ec"]),
    "g5patterns": ("Ordered pairs from two number patterns", "5.OA.B.3",
                   ["8a9af9bf-82b8-5b6a-a19b-274dca8e60a0", "20eff432-6538-5c5a-862a-cc9e7c5275a6"]),
    "g5cubes": ("Volume by counting unit cubes", "5.MD.C.4", ["7f339f4c-abc1-50e7-a0f3-448af44eabec"]),
    "g5shapeattr": ("Attributes of a category apply to its subcategories", "5.G.B.3",
                    ["51e2d683-9271-50f3-8bab-f3d5766156fd"]),
    "g5shapeclass": ("Classify quadrilaterals by their properties", "5.G.B.4",
                     ["175a45df-f09a-50cd-b5f3-54826ac750a7"]),
    "g5lineplot": ("Use fraction operations on a line plot", "5.MD.B.2",
                   ["fcae5c49-fbc6-5f91-990b-7a786b798824"]),
    "g5gridread": ("Interpret coordinates of points in context", "5.G.A.2",
                   ["d2cd8103-3cd7-50de-bb43-390aeff1de3d"]),
    # Tests N, O and P: the never-asked grade-6 standards in the batch plan.
    "g6ratio_write": ("Write a ratio using ratio language", "6.RP.A.1",
                      ["6e6acf93-1f84-564c-8f6f-22c206e5f633", "70393172-f85d-520e-86d2-27ef4b1966d0"]),
    "g6volfrac": ("Volume of a box with a fractional edge (V = lwh)", "6.G.A.2",
                  ["319c693b-b89f-5532-8d83-d3e00a97dce3"]),
    "g6coef": ("Identify the coefficient in an expression", "6.EE.A.2.b",
               ["adfe0503-3bf5-5312-898c-aa649df77f3f"]),
    "g6exp": ("Evaluate an expression with whole-number exponents", "6.EE.A.1",
              ["fe47029d-1ca7-54ae-adb2-098430e3d2a7"]),
    "g6statq": ("Identify a statistical question", "6.SP.A.1",
                ["3fd3c652-c7ac-5615-b8b7-50ff7718d89a"]),
    "g6unitrate": ("Find a unit rate from a real-world ratio", "6.RP.A.2",
                   ["b9b94f31-b58b-5e26-9efe-680b167046ba"]),
    "g6fdivword": ("Divide a fraction by a fraction in a word problem", "6.NS.A.1",
                   ["133abb93-2720-50fc-a417-2fb6d67d32c5", "bc5dfb39-c4f5-5c20-acd5-13e303f5bace"]),
    "g6expr_write": ("Write an expression from a phrase with a letter", "6.EE.A.2.a",
                     ["16e16ca9-6704-56a1-b0f9-04d9fd582f4a"]),
    "g6spread": ("Describe the spread of a data set", "6.SP.A.2",
                 ["ee7501cd-3428-5e0b-944e-8ccaba003efd"]),
    # Tests Q, R and S: the next batch plan after N, O and P were marked.
    "g6evalexp": ("Evaluate an expression with an exponent for a given value", "6.EE.A.2.c",
                  ["5702c4ef-fbfc-533e-b5b5-a5cc126e7c3e", "ceb07b7c-b1cf-52cc-97ee-192d8a291f90"]),
    "g6distrib": ("Expand an expression with the distributive property", "6.EE.A.3",
                  ["977bc6f0-47f9-5d5f-942d-4f3477d4a2fe"]),
    "g6mean": ("Find the mean of a data set in context", "6.SP.B.5",
               ["912cf934-0cdc-5c68-ad4e-133023e02d82"]),
    # Sheets AC-AE: problem solving with heuristics. These ask the child to
    # reason about fractions rather than execute a procedure - choose the
    # operators, place the digits, equalise two amounts, estimate before
    # computing. Same standards, different demand.
    "g5fpuzzle_op": ("Choose + or - to make a fraction equation true", "5.NF.A.1",
                     ["d2565c2d-3930-54d3-864e-e532fd65cf6c",
                      "3f8f80e7-a5c3-56e5-bf2d-90c5bb5f4f08"]),
    "g5fpuzzle_digit": ("Place digits to make a fraction equation true", "5.NF.A.1",
                        ["3f8f80e7-a5c3-56e5-bf2d-90c5bb5f4f08"]),
    "g5fequal": ("Equalise two amounts by moving part of one", "5.NF.A.2",
                 ["ed662f1f-210b-5895-8841-60c021a792c2"]),
    "g5fbench": ("Use a benchmark fraction to judge whether a sum is reasonable", "5.NF.A.2",
                 ["1f6b0f81-22fb-5021-975c-b3a00269a1e9"]),
    "g6expr_id": ("Identify the expression for a phrase", "6.EE.A.2.a",
     ["115636bf-01c2-5c26-be47-a29f933a2974"]),
    "g5triclass": ("Classify triangles in a hierarchy", "5.G.B.4",
     ["8bd3a000-9afe-577e-8781-dd8b8d493289"]),
    "g5fmuleq": ("Write an equation for a fraction multiplication problem", "5.NF.B.6",
     ["ea894526-30b5-50a6-b312-6b4cfe38d624"]),
    "g6expwrite": ("Write a repeated product using an exponent", "6.EE.A.1",
     ["1f44c510-590f-575c-98ca-c19f2bbfd4c6"]),
    "g6factor": ("Factor an expression with the distributive property", "6.EE.A.3",
     ["8819fa6b-bd86-58b7-badd-df03a195db74"]),
    "g6opposite": ("Use signs for quantities in opposite directions", "6.NS.C.5",
     ["f57f8f6c-ec91-5b37-9632-fdb36c088666"]),
    "g6lcm": ("Find the least common multiple of two numbers", "6.NS.B.4",
     ["926bf4b0-e045-536b-ac02-2089d77cbf6c"]),
    "g5volspace": ("Volume as the space an object takes up", "5.MD.C.3",
     ["af5ac1f9-631b-583e-a202-f436b2c6065f"]),
    "g5exprread": ("Interpret an expression without evaluating it", "5.OA.A.2",
     ["fe00d7de-e6dc-58e5-b9ea-66e330a42eaa"]),
    "g6entity": ("View part of an expression as one quantity", "6.EE.A.2.b",
     ["1ca4a9fc-2a7b-50b8-b67a-3b850141a649"]),
    "g6equivsub": ("Use substitution to test whether expressions are equivalent", "6.EE.A.4",
     ["67cfaafc-d884-51af-b809-d3beb5308379"]),
    "g7ratmix": ("Add and subtract rational numbers", "7.NS.A.1.d",
     ["ce4afd4b-6f1d-5d6f-83df-ac9b90a40250"]),
    "g6deptable": ("Relate a table to an equation for a dependent variable", "6.EE.C.9",
     ["d29c0749-bd31-5ad3-8a3c-2a24769df8ce", "cc56ee36-cbb8-5387-b845-f41585c0660e"]),
    "g6fdivread": ("Interpret a quotient of fractions", "6.NS.A.1",
     ["63c4ca02-f441-59d8-af9b-681477d17f16"]),
    "g6ineqmath": ("Write an inequality for a mathematical condition", "6.EE.B.8",
     ["99fa4be6-09b5-5881-93be-8abcae5d7f71"]),
    "g4multi_plain": ("Solve a multi-step problem with the four operations", "4.OA.A.3",
     ["7e561083-58c0-554a-8cb0-ff5621464fad"]),
    "g5shapeattr2": ("Attributes of a category of figures apply to its subcategories", "5.G.B.3",
     ["e3e2af8b-6691-5559-b154-8d58303dde02"]),
    "g5fbetween": ("Identify the two whole numbers a fraction falls between", "5.NF.B.3",
     ["677ac9ea-e253-574e-9754-46a693260709"]),
    "g5patrel": ("Identify the relationship between corresponding terms", "5.OA.B.3",
     ["3e8126aa-6241-5782-9e20-7fa694a61e5a"]),
    "g6evalreal": ("Evaluate an expression in a real-world context", "6.EE.A.2.c",
     ["06806313-cfe4-5d7d-9646-fdcf8520cadf"]),
    "g6substineq": ("Use substitution to test an inequality", "6.EE.B.5",
     ["8fec2d18-79bd-53a4-8ef9-c4b7ee7a15d5", "a9e1847a-b8cc-5abb-9476-18e1ddb542ea"]),
    "g6gcf": ("Find the greatest common factor of two numbers", "6.NS.B.4",
              ["9bf54462-5fd0-59bf-8360-cd503e45b884"]),
    "g6signed": ("Use a negative number for a real-world quantity", "6.NS.C.5",
                 ["8119c47d-f394-50ff-b630-f4aa64763b52"]),
    "g6equiv": ("Decide whether two expressions are equivalent", "6.EE.A.4",
                ["52a53073-75a3-592d-a9cf-aba403b0d018"]),
    "g7prop_rep": ("Use a proportional relationship to find a missing value", "7.RP.A.2",
                   ["91a4d15a-cda6-510b-ba13-56d5bf536917"]),
    "g6center": ("A measure of center summarizes data with one number", "6.SP.A.3",
                 ["26d22200-e9bb-556c-81c1-c35a4c64a225"]),
    "g6ratiotable": ("Find a missing value in a ratio table", "6.RP.A.3.a",
                     ["23e8528c-1687-5088-9a16-d51bc8a145e6"]),
    "g6unitprice": ("Compare unit prices", "6.RP.A.3.b",
                    ["29e60e03-2920-51de-aff0-cb317dad7e54"]),
    # Tests T, U and V: the batch plan after Q, R and S were marked.
    "g7ratdiv": ("Divide rational numbers using properties of operations", "7.NS.A.2.c",
                 ["c48c1cff-df43-5290-8c24-3a7166311e44"]),
    "g6opp": ("The opposite of the opposite of a number is the number", "6.NS.C.6.a",
              ["a40a923f-8622-5b74-aa84-849e70cfbf65"]),
    "g6ineqpos": ("Read an inequality as positions on a number line", "6.NS.C.7.a",
                  ["e3f2391f-225c-580f-9331-7de98f609d83"]),
    "g6depvar": ("Write an equation for a dependent variable", "6.EE.C.9",
                 ["cc56ee36-cbb8-5387-b845-f41585c0660e"]),
    "g5coord_dist": ("Coordinates from distances to the two axes", "5.G.A.1",
                     ["9a9aba52-8867-53e9-b129-9bdb51a5442b", "ccfcad8c-5c0e-5b3e-8c98-78b149ecdd97"]),
    "g6subst": ("Use substitution to find which value makes an equation true", "6.EE.B.5",
                ["10b7ec1d-8484-542d-b7d8-e556ab71ceb5"]),
    "g6ineqwrite": ("Write an inequality x > c for a real-world condition", "6.EE.B.8",
                    ["56712271-b20c-563b-a20c-9535b5161e72"]),
    "g6abs": ("Absolute value as distance from 0", "6.NS.C.7.c",
              ["62c8cf40-084e-5b4c-ab3f-29f473273582"]),
    "g6convert": ("Use a ratio to convert measurement units", "6.RP.A.3.d",
                  ["18baa937-6c61-5248-93a4-1a5bfbc4e99a"]),
    "g6order": ("Order rational numbers in a real-world context", "6.NS.C.7.b",
                ["0a31d080-83c4-50e6-b6f1-b3fe448cfee9"]),
    "g6absorder": ("Tell absolute value apart from order", "6.NS.C.7.d",
                   ["f1a27da7-7faf-584a-af58-f16752145363"]),
    # Tests W, X and Y: the batch plan after T, U and V were marked.
    "g6quad4": ("Use coordinates to find a point a given distance away (same first coordinate)", "6.NS.C.8",
                ["1ba53b4c-32e9-5cd5-8ee2-6b595e72aa46"]),
    "g4multi": ("Solve a multi-step problem where a remainder must be interpreted", "4.OA.A.3",
                ["e1589f99-6dd3-56a0-b387-32ceadb75cc3", "165bed09-31f6-5e0f-be23-146fd2513912"]),
    "g7fdec": ("Convert a fraction to a decimal using long division", "7.NS.A.2.d",
               ["2ab6ac49-716f-507d-bce0-a9696013c6b2"]),
    "g6quadrant": ("Use the signs of an ordered pair to identify its quadrant", "6.NS.C.6.b",
                   ["ef1f09b2-f01e-5045-8446-28d6c9f74463"]),
    "g6numline": ("Find and position a rational number on a number line", "6.NS.C.6.c",
                  ["36d0fda5-a6ac-58c4-ba46-33343468ac4b"]),
    "g5fbench_sub": ("Use a benchmark fraction to estimate a difference", "5.NF.A.2",
                     ["109ac5cd-8a05-5f94-8bbb-001e3a91e3c8"]),
    "g7ratsub": ("Use properties of operations to subtract rational numbers", "7.NS.A.1.d",
                 ["7aa5ed91-3ba3-5eff-93af-77123a99843d"]),
    "g6speed": ("Solve a constant-speed problem with a unit rate", "6.RP.A.3.b",
                ["29e60e03-2920-51de-aff0-cb317dad7e54"]),
    "g7decrep": ("Tell whether the decimal form of a rational number ends or repeats", "7.NS.A.2.d",
                 ["0bd082cc-be74-564c-9cf4-941f5d959507"]),
    "g6reflect": ("Use the signs in ordered pairs to find a reflection across an axis", "6.NS.C.6.b",
                  ["8e0a9454-edb3-5fb9-be8a-c0f50cff2a4c"]),
    "g7addrw": ("Add and subtract rational numbers to solve a real-world money problem", "7.NS.A.3",
                ["1bff6614-a6c0-5ee1-84a5-0da4f870a38f", "39612eaf-3eed-57be-96d2-4ac4abda7d59"]),
}


def mixed(f):
    """A Fraction written the way a child would: 3 5/6 rather than 23/6."""
    f = F(f)
    if f.denominator == 1:
        return str(f.numerator)
    whole, rem = divmod(f.numerator, f.denominator)
    return f"{whole} {rem}/{f.denominator}" if whole else f"{rem}/{f.denominator}"


def frac(f):
    """A Fraction as the child would write it: 3/10, or a whole number."""
    f = F(f)
    return str(f.numerator) if f.denominator == 1 else f"{f.numerator}/{f.denominator}"

def Q(text, answer, accept, unit_required, work, skill, unit=None, figure=None):
    """`figure` is data for a small drawing in the question box (see draw_figure);
    it goes into the spec as well, so a diagnosis can refer to what was shown."""
    return dict(text=text, answer=answer, accept=accept, unit=unit,
                unit_required=unit_required, working=work, skill=skill, figure=figure)

# Geometry the figure questions compute their answers from.
def _vec(a, b):
    return (b[0] - a[0], b[1] - a[1])


def _parallel(u, v):
    return abs(u[0] * v[1] - u[1] * v[0]) < 1e-9


def is_parallelogram(pts):
    """Both pairs of opposite sides parallel."""
    s = [_vec(pts[i], pts[(i + 1) % 4]) for i in range(4)]
    return _parallel(s[0], s[2]) and _parallel(s[1], s[3])


def cubes_visible(l, w, h):
    """Cubes with at least one face showing (front, top or right) in draw_figure's view."""
    return l * w * h - (l - 1) * (w - 1) * (h - 1)


def net_layout(fig):
    """(faces, labels, dashes) of a net, in the solid's own units, origin bottom-left.

    fig["solid"] is one of
      "box"      l, w, h          a rectangular prism
      "wedge"    a, b, c, length  a prism on a right triangle with legs a, b
      "pyramid"  s, slant         a square pyramid; slant is the height of a side face
    faces are polygons, labels are (text, x, y, side) with side saying where the
    text sits relative to the point. draw_figure draws exactly these faces and
    net_surface_area adds up exactly these faces, so the two cannot disagree.
    """
    def rect(x, y, w, h):
        return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    v = {k: F(str(fig[k])) for k in ("l", "w", "h", "a", "b", "c", "length", "s", "slant") if k in fig}
    assert all(x > 0 for x in v.values()), fig
    if fig["solid"] == "box":
        l, w, h = v["l"], v["w"], v["h"]
        faces = [rect(0, w, w, h), rect(w, w, l, h), rect(w + l, w, w, h), rect(2 * w + l, w, l, h),
                 rect(w, 0, l, w), rect(w, w + h, l, w)]
        labels = [(mixed(l), w + l / 2, F(0), "below"), (mixed(w), w + l, w / 2, "right"),
                  (mixed(h), 2 * (w + l), w + h / 2, "right")]
        return faces, labels, []
    if fig["solid"] == "wedge":
        a, b, c, n = v["a"], v["b"], v["c"], v["length"]
        assert a * a + b * b == c * c, f"not a right triangle: {a}, {b}, {c}"
        faces = [rect(0, a, a, n), rect(a, a, b, n), rect(a + b, a, c, n),
                 [(a, a), (a + b, a), (a, F(0))], [(a, a + n), (a + b, a + n), (a, 2 * a + n)]]
        labels = [(mixed(a), a / 2, a, "below"), (mixed(b), a + b / 2, a, "above"),
                  (mixed(c), a + b + c / 2, a, "below"), (mixed(n), a + b + c, a + n / 2, "right")]
        return faces, labels, []
    if fig["solid"] == "pyramid":
        s, t = v["s"], v["slant"]
        assert 2 * t > s, "the side faces would not meet at a point"
        faces = [rect(t, t, s, s),
                 [(t, t), (t + s, t), (t + s / 2, F(0))], [(t, t + s), (t + s, t + s), (t + s / 2, 2 * t + s)],
                 [(t, t), (t, t + s), (F(0), t + s / 2)], [(t + s, t), (t + s, t + s), (2 * t + s, t + s / 2)]]
        labels = [(mixed(s), t + s / 2, t, "above"), (mixed(t), t + s + t / 2, t - s / 8, "below")]
        # The height of a side face, dashed, and measured on a line outside the net:
        # a number inside the triangle would sit on its edges.
        y = t - s / 8
        return faces, labels, [((t + s, t + s / 2), (2 * t + s, t + s / 2)),
                               ((t + s, y), (2 * t + s, y)),
                               ((2 * t + s, y), (2 * t + s, t + s / 2))]
    raise ValueError(f"unknown solid {fig['solid']!r}")


def net_surface_area(fig):
    """Total area of the faces draw_figure prints for this net, as a Fraction."""
    def area(pts):
        return abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))) / 2
    return sum(area(f) for f in net_layout(fig)[0])


# ---- Pictures for grade 3. As above, each answer is computed from the figure's data.
def clock_time(fig):
    """The time a "clock" figure shows, as the child would write it."""
    return f"{fig['hour']}:{fig['minute']:02d}"


def tile_cells(fig):
    """The unit squares covered by a "tiles" figure's rects, each [x, y, width, height]."""
    return {(x + i, y + j) for x, y, w, h in fig["rects"] for i in range(w) for j in range(h)}


def tile_area(fig):
    return len(tile_cells(fig))


def tile_sides(fig):
    """The outline's sides: (x0, y0, x1, y1, side), side being where the outside is."""
    cells, sides = tile_cells(fig), []
    for side, dx, dy in (("below", 0, -1), ("above", 0, 1), ("left", -1, 0), ("right", 1, 0)):
        flat = dy != 0
        edge = sorted((y, x) if flat else (x, y) for x, y in cells if (x + dx, y + dy) not in cells)
        runs = []
        for line, pos in edge:
            if runs and runs[-1][0] == line and runs[-1][2] == pos:
                runs[-1][2] += 1
            else:
                runs.append([line, pos, pos + 1])
        for line, a, b in runs:
            at = line + (1 if side in ("above", "right") else 0)
            sides.append((a, at, b, at, side) if flat else (at, a, at, b, side))
    return sides


def tile_perimeter(fig):
    return sum(abs(x1 - x0) + abs(y1 - y0) for x0, y0, x1, y1, _ in tile_sides(fig))


# ---- Ways of writing an answer
def _expr_ok(forms, value, **names):
    """Every accepted way of writing an expression must evaluate to `value`.
    Variables are passed by name, e.g. _expr_ok(forms, 2 * 7 - 4, m=7)."""
    for e in forms:
        py = e.replace("×", "*").replace("–", "-").replace("−", "-")
        py = re.sub(r"(\d)([a-z(])", r"\1*\2", py)
        assert eval(py, {}, names) == value, e


def _neg(v):
    return [f"{s}{t}" for s in ("–", "-") for t in dict.fromkeys((mixed(-v), frac(-v)))]


def _nb(s):
    """Non-breaking spaces inside an answer option, so '2 1/4' never splits across lines."""
    return s.replace(" ", " ")


assert cubes_visible(4, 3, 2) == 18 and cubes_visible(3, 2, 3) == 14
assert net_surface_area({"solid": "box", "l": 5, "w": 3, "h": 2}) == 2 * (15 + 10 + 6)
assert net_surface_area({"solid": "wedge", "a": 3, "b": 4, "c": 5, "length": 6}) == 2 * 6 + 6 * (3 + 4 + 5)
assert net_surface_area({"solid": "pyramid", "s": 6, "slant": 5}) == 36 + 4 * 15
_L = {"rects": [[0, 0, 8, 3], [0, 3, 3, 3]]}             # an L: 8 x 3 with 3 x 3 on top
assert (tile_area(_L), tile_perimeter(_L), len(tile_sides(_L))) == (33, 28, 6)
assert clock_time({"hour": 4, "minute": 7}) == "4:07"


def finish(tests, wrong):
    """Attach the known wrong answers to each sheet's questions, and check the sheet."""
    for code, qs in tests:
        for i, q in enumerate(qs):
            cw = wrong.get(code, {}).get(i + 1) or q.get("wrong", {})
            assert not (set(cw) & set(q["accept"])), (code, i + 1)
            q["common_wrong_answers"] = cw
        # The sheet is a 2x5 grid. Nine questions leaves a blank cell, and nothing
        # noticed when it happened.
        assert len(qs) == 10, f"Test {code} has {len(qs)} questions, the sheet holds 10"


# ---------------- Layout ----------------
W, H = A4
M = 40
NAVY = colors.HexColor("#1F3A5F")
GREY = colors.HexColor("#6B7280")
LINE = colors.HexColor("#C9CED6")
FAINT = colors.HexColor("#9CA3AF")

qstyle = ParagraphStyle("q", fontName="Helvetica", fontSize=11, leading=14.5)
small = ParagraphStyle("s", fontName="Helvetica", fontSize=9.5, leading=12.5)
cell = ParagraphStyle("c", fontName="Helvetica", fontSize=10, leading=13)
cellb = ParagraphStyle("cb", fontName="Helvetica-Bold", fontSize=10, leading=13)

MK = 16          # corner marker size (pt)
MK_INSET = 18    # distance from page edge
# Marker centres; the JSON regions are normalised to the rectangle between them
MX0, MX1 = MK_INSET + MK / 2, W - MK_INSET - MK / 2
MY0, MY1 = MK_INSET + MK / 2, H - MK_INSET - MK / 2   # PDF coords (origin bottom-left)

def norm(x, y, w, h):
    """PDF rect -> [x, y, w, h] as fractions of the marker rectangle, origin top-left."""
    sx, sy = MX1 - MX0, MY1 - MY0
    return [round((x - MX0) / sx, 4), round((MY1 - (y + h)) / sy, 4), round(w / sx, 4), round(h / sy, 4)]

def qr_code(c, payload, x, y, size):
    w = qr.QrCodeWidget(payload, barLevel="M")
    b = w.getBounds()
    d = Drawing(size, size, transform=[size / (b[2] - b[0]), 0, 0, size / (b[3] - b[1]), 0, 0])
    d.add(w)
    renderPDF.draw(d, c, x, y)

# ---------------- Figures ----------------
# Small drawings inside a question box, top right. Every answer that depends on
# a figure is computed from the same data the figure is drawn from.
FIG_W, FIG_H = 112, 74


def draw_figure(c, fig, fx, fy, fw, fh):
    kind = fig["kind"]
    c.saveState()
    c.setLineWidth(0.7); c.setStrokeColor(colors.black)
    if kind == "cubes":
        l, w, h = fig["l"], fig["w"], fig["h"]
        dx, dy = 0.45, 0.35                                   # depth, in cube sizes
        s = min(fw / (l + dx * w), fh / (h + dy * w))
        ox = fx + (fw - s * (l + dx * w)) / 2
        oy = fy + (fh - s * (h + dy * w)) / 2
        # Painter's order: back rows first, bottom up, left to right, so nearer
        # cubes cover the hidden edges of the ones behind.
        for y in reversed(range(w)):
            for z in range(h):
                for x in range(l):
                    bx, by = ox + x * s + y * dx * s, oy + z * s + y * dy * s
                    def poly(pts, grey):
                        c.setFillColor(colors.Color(grey, grey, grey))
                        path = c.beginPath(); path.moveTo(*pts[0])
                        for pt in pts[1:]: path.lineTo(*pt)
                        path.close(); c.drawPath(path, stroke=1, fill=1)
                    poly([(bx, by), (bx + s, by), (bx + s, by + s), (bx, by + s)], 0.93)
                    poly([(bx, by + s), (bx + s, by + s), (bx + s + dx * s, by + s + dy * s),
                          (bx + dx * s, by + s + dy * s)], 0.99)
                    poly([(bx + s, by), (bx + s + dx * s, by + dy * s),
                          (bx + s + dx * s, by + s + dy * s), (bx + s, by + s)], 0.80)
    elif kind == "shapes":
        cw, ch = fw / 2, fh / 2
        for i, shp in enumerate(fig["shapes"]):
            cx, cy = fx + (i % 2) * cw, fy + fh - (i // 2 + 1) * ch
            sc = min(cw - 14, ch - 6)
            pts = [(cx + 12 + px * sc, cy + 3 + py * sc) for px, py in shp["pts"]]
            path = c.beginPath(); path.moveTo(*pts[0])
            for pt in pts[1:]: path.lineTo(*pt)
            path.close(); c.setFillColor(colors.HexColor("#E8EDF4")); c.drawPath(path, stroke=1, fill=1)
            c.setFillColor(colors.black); c.setFont("Helvetica-Bold", 9)
            c.drawString(cx + 2, cy + ch / 2 - 3, shp["label"])
    elif kind == "lineplot":
        d, top = fig["denominator"], F(fig["max"])
        ticks = int(top * d)
        x0, x1, base = fx + 8, fx + fw - 8, fy + 14
        c.line(x0, base, x1, base)
        c.setFont("Helvetica", 6.5); c.setFillColor(colors.black)
        for t in range(ticks + 1):
            tx = x0 + (x1 - x0) * t / ticks
            c.line(tx, base - 3, tx, base + 3)
            c.drawCentredString(tx, base - 10, frac(F(t, d)) if t else "0")
        c.setFont("Helvetica-Bold", 8)
        for val, n in fig["values"].items():
            tx = x0 + (x1 - x0) * float(F(val) / top)
            for k in range(n):
                c.drawCentredString(tx, base + 6 + k * 8, "x")
        c.setFont("Helvetica", 6.5)
        c.drawCentredString((x0 + x1) / 2, fy + fh - 6, fig["caption"])
    elif kind == "grid":
        n = fig["size"]
        cell = min((fw - 14) / n, (fh - 12) / n)
        gx, gy = fx + 12, fy + 9
        c.setStrokeColor(colors.HexColor("#B0B6BE")); c.setLineWidth(0.4)
        for k in range(n + 1):
            c.line(gx + k * cell, gy, gx + k * cell, gy + n * cell)
            c.line(gx, gy + k * cell, gx + n * cell, gy + k * cell)
        c.setStrokeColor(colors.black); c.setLineWidth(0.9)
        c.line(gx, gy, gx + n * cell, gy); c.line(gx, gy, gx, gy + n * cell)
        c.setFont("Helvetica", 6); c.setFillColor(colors.black)
        for k in range(n + 1):
            c.drawCentredString(gx + k * cell, gy - 7, str(k))
            c.drawRightString(gx - 2, gy + k * cell - 2, str(k))
        for label, (px, py) in fig["points"].items():
            c.circle(gx + px * cell, gy + py * cell, 1.8, stroke=0, fill=1)
            c.setFont("Helvetica-Bold", 7.5)
            c.drawString(gx + px * cell + 2.5, gy + py * cell + 2.5, label)
    elif kind == "net":
        faces, labels, dashes = net_layout(fig)
        nw = float(max(x for f in faces for x, _ in f))
        nh = float(max(y for f in faces for _, y in f))
        # Room for a label right of the net, and for one below it plus the unit line.
        rm, bm = 12, 16
        s = min((fw - rm) / nw, (fh - bm) / nh)
        ox, oy = fx + (fw - rm - s * nw) / 2, fy + bm + (fh - bm - s * nh) / 2
        at = lambda pt: (ox + float(pt[0]) * s, oy + float(pt[1]) * s)
        c.setFillColor(colors.HexColor("#E8EDF4"))
        for f in faces:
            path = c.beginPath(); path.moveTo(*at(f[0]))
            for pt in f[1:]: path.lineTo(*at(pt))
            path.close(); c.drawPath(path, stroke=1, fill=1)
        c.setDash(2, 1.5)
        for p0, p1 in dashes:
            c.line(*at(p0), *at(p1))
        c.setDash()
        c.setFillColor(colors.black); c.setFont("Helvetica-Bold", 7)
        for text, lx, ly, side in labels:
            px, py = at((lx, ly))
            if side == "right":
                c.drawString(px + 2.5, py - 2.5, text)
            else:
                c.drawCentredString(px, py + (2 if side == "above" else -7.5), text)
        c.setFont("Helvetica", 6.5)
        c.drawCentredString(fx + fw / 2, fy + 1, f"lengths in {fig['unit']}")
    elif kind == "clock":
        assert 1 <= fig["hour"] <= 12 and 0 <= fig["minute"] < 60, fig
        r = fh / 2 - 1
        cx, cy = fx + fw / 2, fy + fh / 2
        pt = lambda turn, d: (cx + d * math.sin(2 * math.pi * turn), cy + d * math.cos(2 * math.pi * turn))
        c.circle(cx, cy, r, stroke=1, fill=0)
        c.setFillColor(colors.black); c.setFont("Helvetica", 7)
        for k in range(60):
            c.setLineWidth(0.9 if k % 5 == 0 else 0.35)
            c.line(*pt(k / 60, r), *pt(k / 60, r - (4 if k % 5 == 0 else 2.5)))
        for k in range(1, 13):
            x, y = pt(k / 12, r - 9)
            c.drawCentredString(x, y - 2.5, str(k))
        c.setLineCap(1)
        c.setLineWidth(2.2); c.line(cx, cy, *pt((fig["hour"] % 12 + fig["minute"] / 60) / 12, r * 0.38))
        c.setLineWidth(1.0); c.line(cx, cy, *pt(fig["minute"] / 60, r - 14))          # short of the numbers
        c.circle(cx, cy, 1.6, stroke=0, fill=1)
    elif kind == "fractions":
        # One bar or circle per model, the same size, so they share a whole.
        ms = fig["models"]
        assert 1 <= len(ms) <= 2 and all(0 <= m["shaded"] <= m["parts"] for m in ms), fig
        shade = colors.HexColor("#8FA3BF")
        c.setFont("Helvetica-Bold", 8)
        for i, m in enumerate(ms):
            n, k = m["parts"], m["shaded"]
            if fig["shape"] == "bar":
                bh = 20
                x0, bw = fx + 12, fw - 14
                y0 = fy + fh - 8 - bh - i * (bh + 12)
                for j in range(n):
                    c.setFillColor(shade if j < k else colors.white)
                    c.rect(x0 + j * bw / n, y0, bw / n, bh, stroke=1, fill=1)
                lx, ly = fx + 2, y0 + bh / 2 - 3
            else:
                r = 24 if len(ms) == 2 else 32
                cx = fx + fw * (2 * i + 1) / (2 * len(ms))
                cy = fy + fh / 2 + (5 if len(ms) == 2 else 0)
                for j in range(n):
                    c.setFillColor(shade if j < k else colors.white)
                    c.wedge(cx - r, cy - r, cx + r, cy + r, 90 - 360 * (j + 1) / n, 360 / n, stroke=1, fill=1)
                lx, ly = cx - 2.5, cy - r - 10
            c.setFillColor(colors.black)
            c.drawString(lx, ly, m.get("label", ""))
    elif kind == "numberline":
        # Whole numbers are printed; `points` are letters at a count of parts from the
        # left end, which is `min` (0 if not given). `label_every` prints fewer numbers.
        d, low, every = fig["parts"], fig.get("min", 0), fig.get("label_every", 1)
        tick = fig.get("tick", 1)               # a whole step between printed ticks (default 1)
        top = (fig["max"] - low) // tick
        x0, x1, y = fx + 6, fx + fw - 6, fy + fh / 2
        c.line(x0 - 4, y, x1 + 4, y)
        c.setFillColor(colors.black); c.setFont("Helvetica", 8)
        for t in range(top * d + 1):
            tx, whole = x0 + (x1 - x0) * t / (top * d), t % d == 0
            c.line(tx, y - (5 if whole else 3), tx, y + (5 if whole else 3))
            if whole and (low + t // d * tick) % every == 0:
                c.drawCentredString(tx, y - 14, str(low + t // d * tick).replace("-", "–"))
        c.setFont("Helvetica-Bold", 8.5)
        for a, b, text in fig.get("jumps", []):
            # A hop from a to b (counts of parts from the left end), dotted, labelled above
            xa, xb = (x0 + (x1 - x0) * t / (top * d) for t in (a, b))
            hgt = min(12, abs(xb - xa) * .6)
            c.setDash(1.2, 1.5); c.setLineWidth(.7)
            path = c.beginPath(); path.moveTo(xa, y + 2); path.curveTo(xa, y + 2 + hgt, xb, y + 2 + hgt, xb, y + 2)
            c.drawPath(path, stroke=1, fill=0); c.setDash(); c.setLineWidth(1)
            c.setFont("Helvetica", 6.5); c.drawCentredString((xa + xb) / 2, y + 4 + hgt, text); c.setFont("Helvetica-Bold", 8.5)
        for label, t in fig["points"].items():
            assert 0 <= t <= top * d, fig
            tx = x0 + (x1 - x0) * t / (top * d)
            c.circle(tx, y, 2.3, stroke=0, fill=1)
            c.drawCentredString(tx, y + 8, label)
    elif kind == "bars":
        step, top = fig["step"], fig["max"]
        assert top % step == 0 and all(0 <= v <= top and 2 * v % step == 0 for v in fig["data"].values()), fig
        x0, x1, y0, y1 = fx + 14, fx + fw, fy + 10, fy + fh - 11
        c.setFillColor(colors.black); c.setFont("Helvetica", 6)
        for v in range(0, top + 1, step):
            y = y0 + (y1 - y0) * v / top
            c.setStrokeColor(colors.HexColor("#B0B6BE")); c.setLineWidth(0.4); c.line(x0, y, x1, y)
            c.drawRightString(x0 - 2, y - 2, str(v))
        c.setStrokeColor(colors.black); c.setLineWidth(0.8)
        w = (x1 - x0) / len(fig["data"])
        for i, (label, v) in enumerate(fig["data"].items()):
            c.setFillColor(colors.HexColor("#8FA3BF"))
            c.rect(x0 + (i + 0.2) * w, y0, 0.6 * w, (y1 - y0) * v / top, stroke=1, fill=1)
            c.setFillColor(colors.black); c.drawCentredString(x0 + (i + 0.5) * w, y0 - 8, label)
        c.line(x0, y0, x1, y0); c.line(x0, y0, x0, y1)
        c.setFont("Helvetica-Bold", 6.5); c.drawCentredString((x0 + x1) / 2, fy + fh - 6, fig["caption"])
    elif kind == "ruler":
        # Smaller than life: to be read, not used. Inches are marked in quarters and
        # centimeters (unit="cm") in whole ones. `start` lays the object off the zero.
        top, start, cm = fig["max"], F(fig.get("start", 0)), fig.get("unit") == "cm"
        length, marks = F(fig["length"]), 1 if cm else 4
        assert 0 < length and start + length <= top and (marks * (length + start)).denominator == 1, fig
        x0, x1, y = fx + 5, fx + fw - 5, fy + 36
        at = lambda v: x0 + (x1 - x0) * float(F(v) / top)
        c.setFillColor(colors.HexColor("#8FA3BF")); c.rect(at(start), y + 8, at(length) - x0, 9, stroke=1, fill=1)
        c.setDash(1.5, 1.5); c.setLineWidth(0.5); c.line(at(start + length), y + 8, at(start + length), y)
        if start:
            c.line(at(start), y + 8, at(start), y)
        c.setDash()
        c.setLineWidth(0.7); c.rect(fx + 1, y - 22, fw - 2, 22, stroke=1, fill=0)
        c.setFillColor(colors.black); c.setFont("Helvetica", 7.5)
        for q in range(0, 4 * top + 1, 4 // marks):
            c.line(at(F(q, 4)), y, at(F(q, 4)), y - (10 if q % 4 == 0 else 7 if q % 2 == 0 else 4))
            if q % 4 == 0:
                c.drawCentredString(at(F(q, 4)), y - 18.5, str(q // 4))
        c.setFont("Helvetica", 6.5); c.drawCentredString(fx + fw / 2, fy + 4, ("centimeters" if cm else "inches") + " (not actual size)")
    elif kind == "jug":
        top, step, every = fig["max"], fig["step"], fig.get("label_every", fig["step"])
        assert 0 <= fig["level"] <= top and top % step == 0 and every % step == 0, fig
        x0, x1, y0, y1 = fx + 34, fx + 84, fy + 3, fy + fh - 8
        at = lambda v: y0 + (y1 - y0) * v / top
        c.setFillColor(colors.HexColor("#C9D7EA")); c.rect(x0, y0, x1 - x0, at(fig["level"]) - y0, stroke=0, fill=1)
        c.setLineWidth(1.1); c.line(x0, y1 + 5, x0, y0); c.line(x0, y0, x1, y0); c.line(x1, y0, x1, y1 + 5)
        c.line(x0, at(fig["level"]), x1, at(fig["level"]))
        c.setLineWidth(0.6); c.setFillColor(colors.black); c.setFont("Helvetica", 7)
        for v in range(step, top + 1, step):
            c.line(x0, at(v), x0 + (9 if v % every == 0 else 5), at(v))
            if v % every == 0:
                c.drawRightString(x0 - 3, at(v) - 2.5, f"{v} {fig['unit']}")
    elif kind == "scale":
        # A half-circle dial, 0 on the left.
        top, step, every = fig["max"], fig["step"], fig.get("label_every", fig["step"])
        assert 0 <= fig["value"] <= top and top % step == 0 and every % step == 0, fig
        r, cx, cy = 42, fx + fw / 2, fy + 12
        pt = lambda v, d: (cx - d * math.cos(math.pi * v / top), cy + d * math.sin(math.pi * v / top))
        c.arc(cx - r, cy - r, cx + r, cy + r, 0, 180); c.line(cx - r, cy, cx + r, cy)
        c.setFillColor(colors.black); c.setFont("Helvetica", 6.5)
        for v in range(0, top + 1, step):
            big = v % every == 0
            c.setLineWidth(0.8 if big else 0.4); c.line(*pt(v, r), *pt(v, r - (6 if big else 3.5)))
            if big:
                x, y = pt(v, r + 3)
                side = v * 2 - top
                (c.drawCentredString if side == 0 else c.drawRightString if side < 0 else c.drawString)(x, y - (0 if side == 0 else 1), str(v))
        c.setLineWidth(1.5); c.line(cx, cy, *pt(fig["value"], r - 7)); c.circle(cx, cy, 2.2, stroke=0, fill=1)
        c.setFont("Helvetica-Bold", 8); c.drawCentredString(cx, cy - 10, fig["unit"])
    elif kind == "tiles":
        # A shape made of unit squares. grid=True prints the squares to be counted;
        # otherwise every side is labelled with its length, except the `hide` ones
        # (positions in tile_sides). `split` draws a dashed line at that x.
        cells, sides = tile_cells(fig), tile_sides(fig)
        nw, nh = max(x for x, _ in cells) + 1, max(y for _, y in cells) + 1
        grid = fig.get("grid", False)
        # A grid has no lengths to put the unit beside, so it goes underneath.
        # Otherwise it goes with one length, "10 cm": on a line of its own under
        # the shape it read as a stray word.
        mx, my, foot = (2, 2, 9 if fig.get("unit") else 0) if grid else (13, 10, 0)
        shown = [i for i in range(len(sides)) if not grid and i not in fig.get("hide", [])]
        with_unit = next((i for i in shown if sides[i][4] == "below"), shown[0] if shown else None) if fig.get("unit") else None
        s = min((fw - 2 * mx) / nw, (fh - 2 * my - foot) / nh)
        ox, oy = fx + (fw - s * nw) / 2, fy + foot + (fh - foot - s * nh) / 2
        c.setFillColor(colors.HexColor("#E8EDF4"))
        # Without a grid the squares are outlined in the fill colour, to hide the seams.
        c.setStrokeColor(colors.HexColor("#7C8796" if grid else "#E8EDF4")); c.setLineWidth(0.5)
        for x, y in cells:
            c.rect(ox + x * s, oy + y * s, s, s, stroke=1, fill=1)
        c.setStrokeColor(colors.black); c.setLineWidth(1)
        c.setFillColor(colors.black); c.setFont("Helvetica-Bold", 7.5)
        for i, (xa, ya, xb, yb, side) in enumerate(sides):
            c.line(ox + xa * s, oy + ya * s, ox + xb * s, oy + yb * s)
            if grid or i in fig.get("hide", []):
                continue
            px, py, text = ox + (xa + xb) / 2 * s, oy + (ya + yb) / 2 * s, str(xb - xa + yb - ya)
            if i == with_unit:
                text += f" {fig['unit']}"
            if side == "left": c.drawRightString(px - 2.5, py - 2.5, text)
            elif side == "right": c.drawString(px + 2.5, py - 2.5, text)
            else: c.drawCentredString(px, py + (2.5 if side == "above" else -8), text)
        if "split" in fig:
            c.setDash(2.5, 2); c.setLineWidth(1.2)
            c.line(ox + fig["split"] * s, oy, ox + fig["split"] * s, oy + nh * s); c.setDash()
        if grid and fig.get("unit"):
            c.setFont("Helvetica", 6.5); c.drawCentredString(fx + fw / 2, fy + 1, fig["unit"])
    elif kind in pictures.DRAW:
        pictures.DRAW[kind](c, fig, fx, fy, fw, fh)
    else:
        raise ValueError(f"unknown figure kind {kind!r}")
    c.restoreState()


# The question grid's side margin, narrower than the page margin M. Children's
# answers run off the right end of the box more than any other way, so the 30pt
# this frees goes to wider cells and so wider answer boxes (131 -> 139pt). The
# box is not made taller: the working space above it is already one line or less
# on a quarter of questions, and the crop's margin recovers writing below the box.
# The title lines up with the grid. The QR stays on M, so it lands where
# align_and_crop checks for it. A sheet records the side it was made with
# ("side" in its spec; absent means M), because make_tests rebuilds every sheet
# and an old one must keep the boxes that are on its paper.
SIDE = 25

def _fit(c, text, font, size, width, smallest=8):
    """Draws nothing; the font size at which `text` fits in `width`, down to `smallest`.
    A line that fits keeps its size, so ordinary sheets are unchanged."""
    while size > smallest and stringWidth(text, font, size) > width:
        size -= 0.5
    return size


def questions_page(c, code, qs, spec, with_qr=True):
    # The four corner markers are no longer printed. Registration is done on the
    # ten answer boxes (align_and_crop.py), which survives a cut-off edge; the
    # markers were only ever used by the earlier corner-based alignment and were
    # unreadable on a casually framed photo anyway. The marker RECTANGLE stays as
    # the coordinate frame the spec's regions are normalised to - that is a
    # convention, not something that has to be drawn.
    side = spec.get("side", M)          # sheets made before side was added used M
    payload = spec["qr_payload"]
    # 62pt put the code at 10% of page width, which in a photo taken at any
    # angle or distance drops below the ~3px-per-module the detector needs: one
    # sheet decoded at 85px, two failed at roughly 50-65px and had to be read
    # as whole pages instead. 90pt gives about 45% more linear resolution for
    # the same framing, at no cost but a little margin.
    qsize = 90 if with_qr else -12          # a sheet only to read (a review) needs no code
    if with_qr:
        qr_code(c, payload, W - M - qsize + 4, H - M - qsize + 8, qsize)
    room = W - M - qsize - 12 - side
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 20)
    c.drawString(side, H - M - 14, f"Math Practice Test {code}")
    c.setFillColor(GREY)
    if spec.get("student"):
        c.setFont("Helvetica", _fit(c, spec["student"], "Helvetica", 12, room))
        c.drawString(side, H - M - 36, spec["student"])
    # The rule stops short of the QR instead of running under it: a line across
    # the code is exactly the kind of interference that stops it decoding, and a
    # failed decode drops the sheet onto the less reliable whole-page path.
    c.setStrokeColor(NAVY); c.setLineWidth(1.2)
    c.line(side, H - M - 74, W - M - qsize - 12, H - M - 74)

    # The grid has to start below the QR, not beside it: at 90pt the code
    # reaches down to H - M - 82, and the old top of H - M - 68 ran the first
    # right-hand box underneath it.
    top, bottom = H - M - 86, M + 14
    rows, cols, gap = 5, 2, 10
    bw = (W - 2 * side - gap) / cols
    bh = (top - bottom - gap * (rows - 1)) / rows
    ans_w, ans_h = bw * 0.52, 30
    for i, q in enumerate(qs):
        r, col = divmod(i, cols)
        x = side + col * (bw + gap)
        y = top - r * (bh + gap) - bh
        c.setStrokeColor(LINE); c.setLineWidth(0.8)
        c.roundRect(x, y, bw, bh, 6, stroke=1, fill=0)
        c.setFillColor(NAVY)
        c.circle(x + 16, y + bh - 16, 10, stroke=0, fill=1)
        c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 10.5)
        c.drawCentredString(x + 16, y + bh - 19.6, str(i + 1))
        p = Paragraph(q["text"], qstyle)
        fig = q.get("figure")
        _, ph = p.wrap(bw - 44 - ((FIG_W + 6) if fig else 0), bh)
        p.drawOn(c, x + 32, y + bh - 9 - ph)
        if fig:
            # Top right, clear of the answer box below it, so the regions the
            # photo is aligned on are exactly where they always are.
            draw_figure(c, fig, x + bw - FIG_W - 8, y + bh - 8 - FIG_H, FIG_W, FIG_H)
        # answer box (bottom-right), kept separate from working area
        ax, ay = x + bw - ans_w - 8, y + 8
        c.setStrokeColor(colors.black); c.setLineWidth(1.1)
        c.rect(ax, ay, ans_w, ans_h, stroke=1, fill=0)
        c.setFillColor(GREY); c.setFont("Helvetica", 9)
        c.drawRightString(ax - 6, ay + ans_h / 2 - 3, "Answer")
        # working area = space between question text and answer box
        wy0 = ay + ans_h + 6
        wy1 = y + bh - 12 - ph
        c.setFillColor(FAINT); c.setFont("Helvetica-Oblique", 8)
        c.drawString(x + 10, wy1 - 10, "Working")
        spec["questions"][i]["regions"] = {
            "question_box": norm(x, y, bw, bh),
            "working": norm(x + 4, y + 4, bw - 8, wy1 - y - 4),
            "answer": norm(ax, ay, ans_w, ans_h),
        }
    c.setFillColor(GREY); c.setFont("Helvetica", 8.5)
    c.drawRightString(W - M, M - 2, f"Test {code} · {spec['fingerprint']}  ·  Answer key on page 2")

def skill_of(q):
    """(what it checks, standard, learning components) for a question: from SK for a
    sheet written by hand, from the question itself for one filled from a template."""
    key = q.get("skill") or q.get("template")
    return SK[key] if key in SK else (q["name"], q["standard"], q["parts"])

def answers_page(c, code, qs, spec):
    head = f"Answer Key: Math Practice Test {code}" + (f" ({spec['student']})" if spec.get("student") else "")
    down = 0                                # a title too long for the heading gets its own line
    if spec.get("student") and stringWidth(head, "Helvetica-Bold", 20) > W - 2 * M:
        head, down = f"Answer Key: Math Practice Test {code}", 16
        c.setFillColor(GREY); c.setFont("Helvetica", _fit(c, spec["student"], "Helvetica", 12, W - 2 * M))
        c.drawString(M, H - M - 32, spec["student"])
    c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 20)
    c.drawString(M, H - M - 14, head)
    c.setFillColor(GREY); c.setFont("Helvetica", 10.5)
    c.drawString(M, H - M - 32 - down, "Answers involving money or ages should include units ($, ¢, years). Working shows one way to solve each.")
    c.setStrokeColor(NAVY); c.setLineWidth(1.2)
    c.line(M, H - M - 42 - down, W - M, H - M - 42 - down)
    data = [[Paragraph(h, cellb) for h in ("Q", "Answer", "Working", "Skill checked")]]
    for i, q in enumerate(qs):
        name, std, _ = skill_of(q)
        data.append([Paragraph(str(i + 1), cell), Paragraph(f"<b>{q['answer']}</b>", cell),
                     Paragraph(q["working"], small), Paragraph(f"{name} ({std})", small)])
    avail = W - 2 * M
    t = Table(data, colWidths=[24, 78, avail - 24 - 78 - 140, 140])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EDF4")),
        ("LINEBELOW", (0, 0), (-1, -1), 0.5, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
    ]))
    _, th = t.wrap(avail, H)
    t.drawOn(c, M, H - M - 58 - down - th)
    c.setFillColor(GREY); c.setFont("Helvetica", 8.5)
    c.drawRightString(W - M, M - 2, f"Test {code} · {spec['fingerprint']}  ·  Answer key")

def build_spec(code, qs, student=None, side=SIDE):
    spec = {
        "test_id": code, "fingerprint": None, "qr_payload": None,
        "title": f"Math Practice Test {code}", "page_size": "A4",
        # California adopted CCSS for mathematics; at every standard used here the
        # California framework carries the identical code and identical text, and
        # differs only in its CASE identifier. Checked against both jurisdictions
        # in the Learning Commons knowledge graph, 2026-10-07.
        "standards_jurisdiction": "California / CCSS (identical codes and text at these standards)",
        "regions_note": "Regions are [x, y, width, height] as fractions of the rectangle between the centres of the four corner markers, origin top-left. Warp the photo so the markers map to that rectangle, then crop. The working region is everything below the question text, so it also contains the answer box.",
        "questions": [],
        **({"student": student} if student else {}),
        **({"side": side} if side != M else {}),
    }
    for i, q in enumerate(qs):
        name, std, lcs = skill_of(q)
        spec["questions"].append({
            "id": f"{code}{i+1}", "number": i + 1, "text": q.get("plain") or q["text"],
            "answer": q["answer"], "accept": q["accept"],
            "unit": q["unit"], "unit_required": q["unit_required"],
            "skill": name, "standard": std, "learning_component_ids": lcs,
            "common_wrong_answers": q["common_wrong_answers"],
            **({"figure": q["figure"]} if q.get("figure") else {}),
            # Where the question came from and why it was asked, for sheets made from
            # templates. Kept with the marked answer, so the planner can be studied.
            **{k: q[k] for k in ("template", "reason", "why") if q.get(k)},
        })
    # The regions only exist once the page is laid out, and the fingerprint
    # covers them, so lay it out once on a throwaway canvas first. Nothing on
    # the layout depends on the payload, so the second pass places every box
    # identically.
    spec["qr_payload"] = spec["fingerprint"] = "-"
    questions_page(canvas.Canvas(io.BytesIO(), pagesize=A4), code, qs, spec)
    spec["fingerprint"] = fingerprint(spec)
    spec["qr_payload"] = f"mpt:test={code}&h={spec['fingerprint']}"
    return spec


def render_pdf(code, qs, spec):
    """The two pages, questions and answer key, as PDF bytes."""
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    c.setTitle(f"Math Practice Test {code}")
    questions_page(c, code, qs, spec)
    c.showPage()
    answers_page(c, code, qs, spec)
    c.showPage()
    c.save()
    return buf.getvalue()


def draw(code, qs, student=None, side=SIDE, wrong=None):
    """A sheet from its ten questions: (spec, PDF bytes). `wrong` is the known wrong
    answers by question number, for a sheet written by hand; a template question
    carries its own. The questions passed in are not changed."""
    qs = [dict(q) for q in qs]
    finish([(code, qs)], {code: wrong or {}})
    spec = build_spec(code, qs, student, side)
    return spec, render_pdf(code, qs, spec)


# Underscored helpers too: sheets.py files use them through `from sheetlib import *`.
__all__ = [n for n in globals() if not n.startswith("__")]
