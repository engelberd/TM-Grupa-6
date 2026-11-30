import random

import numpy as np
from sklearn import mixture
from sklearn.metrics import accuracy_score
from sklearn.model_selection import KFold


def filter_recs(recordings:list, **kwargs): ### Zwaraca wszystkie słowniki, które mają podaną w parametrze wartość dla danego klucza
    return [
        d for d in recordings 
        if all(d[k] == v for k, v in kwargs.items())
    ]


def train_gmm(mfcc:np.ndarray, n:int, cov_type:str='diag',reg_cov: float = 1e-2):
    gmm = mixture.GaussianMixture(n_components=n, covariance_type=cov_type,
                              tol=0.0000001, reg_covar=reg_cov, max_iter=300,
                              n_init=1, init_params='random',
                              weights_init=None, means_init=None,precisions_init=None,
                              random_state=16, warm_start=False,
                              verbose=0, verbose_interval=1)
    return gmm.fit(mfcc.T)


def valid(recs:list[dict], valid_models:dict, num_of_tests:int, verbose:int = 0):
    success_no = 0
    fail_no = 0
    for i in range(num_of_tests):
        
        if verbose >= 1:
            print(f"Iteration: {i}\n")
            
        tested = random.randint(0,len(recs)-1)
        tested_file = recs[tested]
        
        if verbose >= 2:
            print(f"File: {tested_file["path"]}\n")
            
        if verbose >= 1:
            print(f"Digit: {tested_file["digit"]}\n")

        results = {}
        for j in valid_models.keys():
            results[j] = round(valid_models[j].score(tested_file["features"].T),2)
            
        if verbose >= 2:
            print(f"Results: \n{results}\n")

        digit = tested_file["digit"]
        digit_guess = max(results, key=results.get)
        
        if verbose >= 1:
            print(f"Digit guess: {digit_guess}\n")
            
        if digit == digit_guess: 
            success_no += 1
            
            if verbose >= 1:
                print("True\n")
                
        else: 
            fail_no += 1
            
            if verbose >= 1:
                print("False\n")
        
    accuracy = round((success_no/num_of_tests)*100,2)

    if verbose >=0:
        print(f"Test of {num_of_tests} iterations ended with {success_no} succesfull guesses and {fail_no} failed guesses {accuracy}% accuracy")


def crossval(recs:np.ndarray,split_speakers:bool = True):
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    
    if split_speakers:
        speakers = np.unique([d["speaker"] for d in recs])
        fold_generator = kf.split(speakers)
    else:
        indices = np.arange(len(recs))
        fold_generator = kf.split(indices)
            
    fold_accuracies = []
    
    itr = 0
    for fold, (train_idx, test_idx) in enumerate(fold_generator, start=1):
        if split_speakers:
            train_recs = [d for d in recs if d["speaker"] in speakers[train_idx]]
            test_recs = [d for d in recs if d["speaker"] in speakers[test_idx]]
        
        else:
            train_recs = [recs[i] for i in train_idx]
            test_recs = [recs[i] for i in test_idx]


        fold_models = {}
        for digit in range(10):
            digit_recs = filter_recs(train_recs, digit=digit)
            conc_mfcc = np.concatenate([d["features"] for d in digit_recs], axis=1)
            fold_models[digit] = train_gmm(conc_mfcc, 4, "diag")

        y_true = []
        y_pred = []

        for rec in test_recs:
            scores = {
                digit: model.score(rec["features"].T)            
                for digit, model in fold_models.items()
                }
            predicted_digit = max(scores, key=scores.get)

            y_true.append(rec["digit"])        
            y_pred.append(predicted_digit)
        
        itr = itr+1
        acc = round(evaluateAcc(y_true, y_pred),2)
        fold_accuracies.append(acc)
        print(f"Fold {itr} accuracy: {acc}")
        
    sr = round(np.mean(fold_accuracies),2)*100
    std = round(np.std(fold_accuracies),2)*100
    print(f"Test of {itr} iterations ended with average score of {sr}% correct guesses. Standard deviation is {std}%.")


def evaluateAcc(y_true, y_pred) -> float: 
    return float(accuracy_score(y_true,y_pred))


def eval_gmm(
    recordings_data,
    n_components:int =4,
    cov_type: str ="diag",
    reg_cov:float =1e-2,
    n_splits:int =5,
):
    kf = KFold(n_splits=n_splits, shuffle=True, random_state=42)
    indices = np.arange(len(recordings_data))
    fold_accs = []

    for train_idx, test_idx in kf.split(indices):
        train_recs = [recordings_data[i] for i in train_idx]
        test_recs = [recordings_data[i] for i in test_idx]

        fold_models = {}
        for digit in range(10):
            digit_recs = filter_recs(train_recs, digit=digit)
            conc_mfcc = np.concatenate([d["features"] for d in digit_recs], axis=1)
            fold_models[digit] = train_gmm(
                conc_mfcc,
                n=n_components,
                cov_type=cov_type,
                reg_cov=reg_cov,
            )

        y_true = []
        y_pred = []
        for rec in test_recs:
            scores = {
            digit: model.score(rec["features"].T)
            for digit, model in fold_models.items()
            }
        y_true.append(rec["digit"])
        y_pred.append(max(scores, key=scores.get))

        fold_accs.append(evaluateAcc(y_true, y_pred))

    mean_acc = float(np.mean(fold_accs)) * 100
    std_acc = float(np.std(fold_accs)) * 100
    return mean_acc, std_acc
