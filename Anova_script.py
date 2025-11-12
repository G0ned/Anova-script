import statsmodels.api as sm
from statsmodels.stats.multicomp import pairwise_tukeyhsd
from scikit_posthocs import posthoc_dunn
from scipy import stats
import scikit_posthocs as sp
import pandas as pd
import pingouin as pg
import matplotlib.pyplot as plt
import xlsxwriter
import os

#Script que analiza automáticamente datos de ANOVA de uno o dos factores, incluyendo pruebas de normalidad y homogeneidad de varianzas, así como análisis post-hoc.
#Dependiendo de los resultados de las pruebas de normalidad y homogeneidad, el script decide si proceder o no con el análisis ANOVA.
#Este script asume que los datos están en un archivo Excel y que el usuario proporciona los nombres de las variables dependientes e independientes.
#El script no contempla los casos en los que ni la normalidad ni la homogeneidad se cumplen, solo analizando cuando se cumplen ambas o cuando solo se cumple la homogeneidad de las varianzas, recurriendo entonces a un análisis Kruskal-Wallis (solo para ANOVA de un factor).

def analysis_ANOVA(dataframe, dv, variables):
    if len(variables) < 2:
        print("Performing one-way ANOVA analysis...")
        groups = [group[dv].values for name, group in dataframe.groupby(variables[0])]
        f_stat, pvalue = stats.f_oneway(*groups)
        return f_stat, pvalue
    else:
        print("Performing two-way ANOVA analysis...")
        #In this case we use the pingoun library
        tw_anova_results = pg.anova(data=dataframe, dv=dv, between=variables, detailed=True)
        return tw_anova_results

def post_hoc(dataframe, dv, variable):
    if len(variable) < 2:
        post_hoc_result = pairwise_tukeyhsd(endog=dataframe[dv], groups=dataframe[variable[0]], alpha=0.05)
        print(post_hoc_result)
        ph_df_result = pd.DataFrame(data=post_hoc_result._results_table.data[1:], columns=post_hoc_result._results_table.data[0])
        return ph_df_result
    else:
        post_hoc_result = {}
        post_hoc_result[variable[0]] = pairwise_tukeyhsd(endog=dataframe[dv], groups=dataframe[variable[0]], alpha=0.05)
        post_hoc_result[variable[1]] = pairwise_tukeyhsd(endog=dataframe[dv], groups=dataframe[variable[1]], alpha=0.05)
        dataframe['interaction'] = dataframe[variable[0]].astype(str) + "_" + dataframe[variable[1]].astype(str)
        post_hoc_result['interaction'] = pairwise_tukeyhsd(endog=dataframe[dv], groups=dataframe['interaction'], alpha=0.05)
        for key in post_hoc_result:
            print(f"Post-hoc results for {key}:")
            print(post_hoc_result[key])


def normality_test(dataframe, dv, variables): #Check the normality on the residuals
    if len(variables) < 2: #Simple model of one variable.
        formula = f"{dv} ~ C({variables[0]})" #C() indicates that the variable is categorical.
    else: #Model with the interaction of both variables
        formula = f"{dv} ~ C({variables[0]}) + C({variables[1]}) + C({variables[0]}):C({variables[1]})"
    
    #Creates the model that explains best the predicted dependent variable.
    model = sm.formula.ols(formula, data=dataframe).fit()

    shapiro_stat, shapiro_p = stats.shapiro(model.resid) #model.resid gives the residuals of the model.

    if shapiro_p > 0.05:
        print("The residuals are normally distributed (fail to reject H0)")
    else:
        print("The residuals are not normally distributed (reject H0)")

    return shapiro_stat, shapiro_p

def levene_test(dataframe, dv, variables):
    if len(variables) <2: #Simple model of one variable. #Here we group the dataframe by one variable to get the different groups. This is needed for the levene test since it requires the different groups as separate arrays.
        groups = [group[dv] for _, group in dataframe.groupby(variables[0])]
        statistic, p_value = stats.levene(*groups)
    else: #Model with the interaction of both variables #Here we group the dataframe by both variables to get the different groups. T
        groups = [group[dv]for _, group in dataframe.groupby(variables)]
        statistic, p_value = stats.levene(*groups)
    if p_value > 0.05:
        print("The variances are homogeneous (fail to reject H0)")
    return statistic, p_value

def data_analysis(dataframe, dv, variables):
    print("1. Check Normality of the residuals")
    shapiro_stat, shapiro_p = normality_test(dataframe, dv, variables)
    print(f"Shapiro-Wilk test results: \nStatistic: {shapiro_stat} \np_value: {shapiro_p}")
    print("\n2. Check Homogeneity of variances")
    levene_stat, levene_p = levene_test(dataframe, dv, variables)
    print(f"Levene test results: \nStatistic: {levene_stat} \np_value: {levene_p}")
    if shapiro_p > 0.05 and levene_p > 0.05:
        print("The residuals are normally distributed (p > 0.05) and the variances are homogeneous (p > 0.05). \nANOVA assumptions are met. \nProceeding with ANOVA analysis...")
        if len(variables) < 2:
            anova_result = analysis_ANOVA(dataframe, dv, variables)
            print(anova_result)
            print("Proceeding with Post-Hoc analysis")
            ph_result = post_hoc(dataframe, dv, variables)
            print(ph_result)
        else:
            anova_result = analysis_ANOVA(dataframe, dv, variables)
            print(anova_result)
            print("Proceeding with Post-Hoc analysis")
            ph_result = post_hoc(dataframe, dv, variables)
            print(ph_result)
    elif shapiro_p > 0.05 and levene_p < 0.05:
        print("The residuals are normally distributed (p > 0.05) but the variance are not homogeneous (p < 0.05). \ANOVA asumptions are not met. \nProceeding with Welch ANOVA analysis...")
        if len(variables) < 2 :
            #Perform Welch ANOVA
            pass
        else:
            #Perform Welch ANOVA for two-way design.
            pass
    elif shapiro_p < 0.05 and levene_p > 0.05:
        print("The residuals are not normally distributed (p < 0.05) but the variances are homogeneous (p > 0.05). \nANOVA assumptions are not met. \nProceeding with Kruskal-Wallis analysis...")
        if len(variables) < 2:
            groups = [group[dv].values for name, group in dataframe.groupby(variables[0])]
            kw_stat, kw_p = stats.kruskal(*groups)
            print(f"Kruskal-Wallis test results: \nStatistic: {kw_stat} \np_value: {kw_p}")
            print("Proceeding with Post-Hoc analysis")
            ph_result = sp.posthoc_dunn(dataframe, val_col=dv, group_col=variables[0], p_adjust='bonferroni')
            print(ph_result)
        else:
            print("Kruskal-Wallis test is not suitable for two-way ANOVA designs. Consider using a different non-parametric test.")
    elif shapiro_p < 0.05 and levene_p < 0.05:
        print("The residuals are not normally distributed (p < 0.05) and the variances are not homogeneous (p < 0.05). \nANOVA assumptions are not met. \nProceeding with Kruskal-Wallis analysis...")
        if len(variables) < 2:
            pass
            #Perform Kruskal-Wallis test
        else:
            pass
            #Perform a suitable two-way non-parametric test.


route = input("Enter the path where the data are located: ")

with open(route, "r") as file:
    df = pd.read_excel(route)
    print(df)

while True:
    dep_var = input("Enter the name of the dependent variable: ")
    var = input("Enter the names of the independent variables separated by a comma: ").split(",")
    var = [v.strip() for v in var] #Remove any leading or trailing whitespace from each variable name.
    data_analysis(dataframe=df, dv=dep_var, variables=var)

    print("Analysis complete.")

    if input("Do you want to perform another analysis? (yes/no): ").lower() != 'yes':
        break
    else:
        continue