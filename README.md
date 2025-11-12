# ANOVA Command-line Tool
Simple Python script to perform one and two way ANOVA analysis through terminal.

# Key Features
* Assumption Testing: The code performs **Shapiro-Wilk** (for normality of residuals) and **Levene's test** (for homogeneity of variances) as the crucial first steps.
* Automated Selection: Depending on the results of both tests, the script automatically performs or suggests the most suitable statistical test.
* Factorial Design: The decision of whether to run a one-way or two-way ANOVA is made based on the number of **independent variables (factors)** passed as parameters to the function.
The code performs Shapiro-Wilk and Levene test in the first place to check for normality of the residuals and homocedasticity.

#Current Statistical Paths
1.  Standard ANOVA: Normality and Homogeneity of Variances are met. Automatically proceeds to ANOVA and **Tukey HSD** post-hoc testing.
2.  Kruskal-Wallis: Normality is violated, but Homogeneity of Variances is met. Performs Kruskal-Wallis (for one-way designs) and **Dunn's post-hoc** test.
3.  Welch's ANOVA (Planned): Normality is met, but Homogeneity of Variances is violated. *(Framework for Welch's ANOVA is included but requires full implementation).*
4.  Assumptions Failed: Both Normality and Homogeneity of Variances are violated. Provides a warning and suggests suitable non-parametric alternatives.
