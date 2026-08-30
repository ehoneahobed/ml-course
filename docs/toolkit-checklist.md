# The toolkit checklist

Every library call a learner should be able to make by the end of The Ladder,
grouped by purpose, with the band that owns it.

Compiled by reading the full transcript of Aakash N S's "Machine Learning with
Python: Zero to GBMs" and taking everything it actually teaches a learner to
call, then adding what that course leaves out. Hold the ladder against this
list. A band that claims a capability but never shows the call has not taught it.

Marked `[gap]` where nothing in the ladder currently teaches it.

## Getting data in — bands 0, 16

    pd.read_csv(path, sep=, usecols=, dtype={}, parse_dates=[], nrows=, skiprows=)
    pd.read_parquet / df.to_parquet          speed, band 11
    df.to_csv(name, index=None)              index=None or you ship a phantom column
    urllib.request.urlretrieve
    kaggle datasets download                 not opendatasets; Jovian is defunct
    open(path).read()

## Looking at it — band 0

    df.info() .describe() .head() .shape .columns
    df.isna().sum().sort_values(ascending=False)
    series.value_counts()  step 0    .nunique()  step 4    .unique()  step 0
    df.corr()  sns.heatmap(corr, annot=True)
    df.select_dtypes(include=["object", "string"])   step 4, Bronze only
    df.select_dtypes(include=np.number)              [gap]
    df.sample(frac=)  .copy()  .sort_values()  .iloc[]  boolean masks

## Getting it into a shape a model accepts — band 4 [the whole band is new]

    df.dropna(subset=[target], inplace=True)      [gap] kill missing targets first
    inputs = df[input_cols].copy()                DataFrame
    targets = df[target_col]                      Series. Different types, on purpose.
    SimpleImputer(strategy='mean')  .fit()  .statistics_    step 4
    the same imputer's .transform()                        [gap]
    MinMaxScaler()  .fit(train)  .transform()              step 4
    StandardScaler()  .data_min_  .mean_                   [gap]
    OneHotEncoder(sparse_output=False, handle_unknown='ignore')   step 4
        .set_output(transform='pandas')  .fit(train)              step 4
        .get_feature_names_out()  .transform()                    step 4
        .categories_                                              [gap]
    pd.get_dummies(frame, dtype=int)                              step 4
    (series == 'yes').astype(int)                 two answers: steps 2 and 4
    series.map({'no': 0, 'yes': 1})               [gap] same job, other spelling
    X_train = train_inputs[numeric_cols + encoded_cols]

Three things this band exists to drill, and all three are invisible in a lecture:
assigning the transformed array back into the DataFrame's columns; fitting on
train only and transforming everything with that same fitted object; and the
columns coming out in the same order every time.

## Columns you make yourself — band 5 [the whole band is new]

    pd.to_datetime(series)
    series.dt.year .month .day .hour .weekday .isocalendar().week
    df.merge(other, how='left', on=key)           the second table, fanned out
    elapsed time from two dates, as one number
    distance from coordinates, and distance to named landmarks
    a reusable add_features(df) function, applied to train, val, test and one new row

## Splitting — bands 3, 14, 17

    train_test_split(X, y, test_size=, random_state=0)    taught, step 3
    stratify=y                                            [gap] step 7 owns it
    df.duplicated().sum()                                 taught, step 3
    pd.concat([a, b], ignore_index=True)                  taught, step 3
    a second split for validation                         [gap] step 14
    KFold(n_splits=5).split(X)  → train_idxs, val_idxs  → X.iloc[idxs]   [gap] step 14
    cross_val_score(model, X, y, cv=)                     [gap] step 14
    a split on a date, for anything with time in it       [gap] step 17
    a split on the person, not the row                    taught by hand, step 3;
                                                          no call for it yet [gap]

## Models — bands 2, 8 to 13

    LinearRegression  .coef_  .intercept_
    Ridge(alpha=)  Lasso  ElasticNet
    LogisticRegression(solver=, class_weight=)  .predict_proba  .classes_  .coef_
    KNeighborsClassifier(n_neighbors=)          [gap in his course, band 10 here]
    DecisionTreeClassifier / Regressor(max_depth=, max_leaf_nodes=, random_state=)
        .feature_importances_  .tree_.max_depth  .score()
    plot_tree(model, feature_names=, max_depth=2, filled=True)
    export_text(model, feature_names=)
    RandomForestClassifier / Regressor(n_estimators=, max_depth=, max_features=,
        min_samples_leaf=, n_jobs=-1, class_weight=, random_state=)
    XGBRegressor / XGBClassifier(n_estimators=, max_depth=, learning_rate=,
        subsample=, colsample_bytree=, n_jobs=-1, random_state=)
    KMeans(n_clusters=)  .cluster_centers_  .inertia_
    PCA(n_components=)  .components_  .explained_variance_ratio_

Four knobs plus the capacity curve gets 95% of the value: n_estimators,
max_depth, learning_rate, and one of subsample or max_features. Touring every
hyperparameter in the docs is not teaching.

## Scoring — bands 7, 8

    accuracy_score  confusion_matrix(normalize='true')
    precision_score  recall_score  f1_score  classification_report
    roc_curve  roc_auc_score
    root_mean_squared_error  mean_absolute_error  r2_score
    a metric you implement yourself when sklearn has not got it
    a baseline class with .fit and .predict that always answers the mean

## Keeping it — bands 15, 20

    joblib.dump({'model':, 'imputer':, 'scaler':, 'encoder':, 'input_cols':,
                 'numeric_cols':, 'categorical_cols':, 'encoded_cols':}, path)
    joblib.load(path)
    Pipeline(steps=[...])  ColumnTransformer(transformers=[...])
    one new row: dict → [dict] → pd.DataFrame → the same feature function →
      the same fitted transformers → the same column order → model.predict

## Engineering — bands 20 to 24

    functions and modules, one shared place features are built
    pytest, and tests that check data and behaviour, not only code
    FastAPI or Flask, and what the service returns for an input it has never seen
    pip freeze, pinned versions, a Dockerfile that still behaves in six months
    logging, a drift check, and a written trigger for retraining

## Delivering — band 26

    predictions to a hidden test set, in the row order they were given
    sub_df.to_csv('submission.csv', index=None)
    a repo somebody else can clone and run
