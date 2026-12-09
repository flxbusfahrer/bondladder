# =============================================================================
# Survey analysis - "Zinstreppe - User Feedback" (LimeSurvey survey 871913)
# Prints every figure needed for the written report to the R console.
# Uses base R only, so no packages have to be installed.
#
# Scale anchors (taken from the survey structure file limesurvey_survey_871913.lss):
#   all 1-5 questions run from 1 = lowest / most negative to 5 = highest / most positive
#   (understanding: very poor -> very good; tasks: not achieved -> achieved without problems;
#    statements: strongly disagree -> strongly agree; 6-month use: very unlikely -> very likely)
# =============================================================================


# ---- 0. Setup -----------------------------------------------------------------

# Set the working directory to the folder that contains this script and the "Survey" folder
setwd("/Users/felixbeyer/Documents/01 Karriere/Masterstudium/MMM/3rd semester/FIN 608 AI in Finance/Project/Written report/R Workspace/")

# Widen the console output so tables do not wrap onto several lines
options(width = 140)

# Prevent R from printing small or large numbers in scientific notation (e.g. 1e-04)
options(scipen = 999)

# List all response exports of this survey in the Survey folder (each file name carries an export timestamp)
files <- list.files("Survey", pattern = "^survey_871913_responses_.*\\.csv$", full.names = TRUE)

# Pick the newest export: the timestamp format YYYYMMDDhhmmss sorts alphabetically in time order
file <- tail(sort(files), 1)

# Read the CSV: UTF-8 with byte-order mark, keep the German column names unchanged, keep text as text
raw <- read.csv(file, fileEncoding = "UTF-8-BOM", check.names = FALSE, stringsAsFactors = FALSE)

# Stop with an error if the export does not have the expected 41 columns (the column positions below rely on it)
stopifnot(ncol(raw) == 41)


# ---- 1. Helper functions ------------------------------------------------------

# Define a function that turns LimeSurvey's HTML answer text into plain text
clean_html <- function(x) {
  x <- gsub("<br\\s*/?>", " ", x)              # replace HTML line breaks with a space
  x <- gsub("<[^>]+>", "", x)                  # remove all other HTML tags such as <p> or <blockquote>
  x <- gsub("&gt;", ">", x, fixed = TRUE)      # decode the HTML code for ">"
  x <- gsub("&lt;", "<", x, fixed = TRUE)      # decode the HTML code for "<"
  x <- gsub("&auml;", "ä", x, fixed = TRUE)    # decode the HTML code for "ä"
  x <- gsub("&ouml;", "ö", x, fixed = TRUE)    # decode the HTML code for "ö"
  x <- gsub("&uuml;", "ü", x, fixed = TRUE)    # decode the HTML code for "ü"
  x <- gsub("&amp;", "&", x, fixed = TRUE)     # decode the HTML code for "&" (done last on purpose)
  x <- gsub("\\s+", " ", x)                    # collapse runs of spaces and line breaks into one space
  trimws(x)                                    # strip spaces at the start and end and return the result
}

# Define a function that extracts the leading score (1-5) from answers like "<p>4<br>Stimme eher zu</p>" or "4"
to_score <- function(x) {
  as.numeric(sub("^([1-5]).*$", "\\1", clean_html(x)))  # keep only the first digit and convert it to a number
}

# Define a function that translates German answer labels into English ones, keeping the survey's answer order
recode <- function(x, map) {
  x <- clean_html(x)                                    # first remove HTML from the raw answers
  unknown <- setdiff(unique(x[x != ""]), names(map))    # find answers that are not in the translation table
  if (length(unknown) > 0) stop("Unknown answer label(s): ", paste(unknown, collapse = ", "))  # stop if any were found
  factor(unname(map[x]), levels = unname(map))          # translate, and keep all categories (also those nobody chose)
}

# Define a function that prints a section header so the console output is easy to scan
section <- function(title) {
  cat("\n", strrep("=", 90), "\n", title, "\n", strrep("=", 90), "\n", sep = "")  # print a line, the title and another line
}

# Define a function that rounds all numeric columns of a table and prints it without row numbers
show <- function(df, digits = 2) {
  num <- sapply(df, is.numeric)                       # find out which columns are numeric
  df[num] <- lapply(df[num], round, digits = digits)  # round only those columns
  print(df, row.names = FALSE)                        # print the table without the row index
}

# Define a function that returns a frequency table (count and percent) of a categorical variable
freq_table <- function(f) {
  tab <- table(f)                                     # count how often each category occurs (including zero counts)
  data.frame(Category = names(tab),                   # the category labels
             n        = as.integer(tab),              # the counts
             Percent  = 100 * as.integer(tab) / length(f))  # the counts as a share of all respondents
}

# Define a function that summarises several 1-5 items: centre, spread and the share of high and low answers
likert_summary <- function(df, labels) {
  data.frame(
    Item    = labels,                                                  # English label of each item
    n       = sapply(df, function(v) sum(!is.na(v))),                  # number of valid answers
    Mean    = sapply(df, mean, na.rm = TRUE),                          # arithmetic mean
    SD      = sapply(df, sd, na.rm = TRUE),                            # standard deviation (spread around the mean)
    Median  = sapply(df, median, na.rm = TRUE),                        # middle value
    Min     = sapply(df, min, na.rm = TRUE),                           # lowest answer
    Max     = sapply(df, max, na.rm = TRUE),                           # highest answer
    Top2    = sapply(df, function(v) 100 * mean(v >= 4, na.rm = TRUE)),  # "top-2-box": % answering 4 or 5
    Bottom2 = sapply(df, function(v) 100 * mean(v <= 2, na.rm = TRUE)),  # "bottom-2-box": % answering 1 or 2
    row.names = NULL                                                   # do not use the column names as row names
  )
}

# Define a function that shows how many respondents chose each score from 1 to 5, item by item
distribution <- function(df, labels) {
  counts <- t(sapply(df, function(v) table(factor(v, levels = 1:5))))  # count each score 1-5 per item (zeros included)
  data.frame(Item = labels, counts, check.names = FALSE, row.names = NULL)  # add the item labels as first column
}

# Define a function that computes a 95% confidence interval for a mean using the t distribution
ci95 <- function(v) {
  v <- v[!is.na(v)]                                         # drop missing values
  half <- qt(0.975, df = length(v) - 1) * sd(v) / sqrt(length(v))  # half-width = t critical value x standard error
  c(lower = mean(v) - half, upper = mean(v) + half)          # return lower and upper bound
}


# ---- 2. Rename columns and recode answers -------------------------------------

# Give every column a short English name, in the same order as the 41 columns of the export
names(raw) <- c(
  "id", "submitted", "last_page", "language", "seed", "started", "last_activity",            # LimeSurvey metadata (7)
  "age", "occupation",                                                                       # demographics (2)
  "sav_current", "sav_passbook", "sav_callmoney", "sav_equity", "sav_bonds", "sav_cash", "sav_none",  # where savings are held (7)
  "last_compared", "fin_understanding",                                                      # saving behaviour (2)
  "task_account", "task_goals", "task_strategy",                                             # task success (3)
  "sus1", "sus2", "sus3", "sus4", "sus6", "sus7", "sus8", "sus9", "sus10",                   # SUS statements, item 5 missing (9)
  "strategy_sensible", "understood_products",                                                # perceived value (2)
  "pay_free", "pay_sub2", "pay_once10", "pay_aum", "pay_dontknow",                           # payment models (5)
  "use_6m",                                                                                  # usage intention (1)
  "oe_confusing", "oe_change", "oe_errors"                                                   # open-ended answers (3)
)

# Create an empty data frame with one row per respondent that will hold the cleaned variables
d <- data.frame(id = raw$id)

# Translate age groups into English labels in the survey's answer order
d$age <- recode(raw$age, c("< 20" = "<20", "20 - 29" = "20-29", "30 - 39" = "30-39", ">40" = "40+"))

# Translate occupation into English labels in the survey's answer order
d$occupation <- recode(raw$occupation, c("Studium" = "Student", "Ausbildung" = "Apprentice / trainee",
                                         "Berufstätig" = "Employed", "Rente" = "Retired", "Sonstiges" = "Other"))

# Translate the "last compared interest rates / switched account" answers into English labels
d$last_compared <- recode(raw$last_compared, c("In den letzten 12 Monaten" = "Within the last 12 months",
                                               "Vor 1 - 2 Jahren" = "1-2 years ago",
                                               "Vor mehr als 2 Jahren" = "More than 2 years ago",
                                               "Noch nie" = "Never"))

# Store the names of the yes/no columns for where savings are held
sav_cols <- c("sav_current", "sav_passbook", "sav_callmoney", "sav_equity", "sav_bonds", "sav_cash", "sav_none")

# Store the English labels for those columns in the same order
sav_labels <- c("Current account", "Passbook savings (Sparbuch)", "Call money (Tagesgeld)",
                "Stocks / ETFs / funds", "Bonds", "Cash", "No savings")

# Turn each "Ja"/"Nein" answer into TRUE/FALSE
d[sav_cols] <- lapply(raw[sav_cols], function(v) v == "Ja")

# Store the names of the yes/no columns for the payment models
pay_cols <- c("pay_free", "pay_sub2", "pay_once10", "pay_aum", "pay_dontknow")

# Store the English labels for the payment models in the same order
pay_labels <- c("Free, financed by bank commissions", "EUR 2 per month subscription", "One-off EUR 10",
                "0.1% p.a. of invested money", "Don't know")

# Turn each "Ja"/"Nein" answer into TRUE/FALSE
d[pay_cols] <- lapply(raw[pay_cols], function(v) v == "Ja")

# Store the names of all plain 1-5 questions (outside the SUS block)
score_cols <- c("fin_understanding", "task_account", "task_goals", "task_strategy",
                "strategy_sensible", "understood_products", "use_6m")

# Convert those answers into numbers 1-5
d[score_cols] <- lapply(raw[score_cols], to_score)

# Store the names of the 9 SUS columns
sus_cols <- c("sus1", "sus2", "sus3", "sus4", "sus6", "sus7", "sus8", "sus9", "sus10")

# Convert the SUS answers (e.g. "<p>4<br>Stimme eher zu</p>") into numbers 1-5
d[sus_cols] <- lapply(raw[sus_cols], to_score)

# Store the three open-ended answers as plain text
d[c("oe_confusing", "oe_change", "oe_errors")] <- lapply(raw[c("oe_confusing", "oe_change", "oe_errors")], clean_html)

# Compute how many minutes each respondent needed (submission time minus start time)
d$minutes <- as.numeric(difftime(as.POSIXct(raw$submitted), as.POSIXct(raw$started), units = "mins"))

# Stop with an error if any numeric answer could not be read (this would show up as NA)
stopifnot(!anyNA(d[c(score_cols, sus_cols)]))


# ---- 3. SUS score (System Usability Scale) ------------------------------------
# SUS = standard 10-statement usability questionnaire (Brooke 1996), scored 0-100.
# This survey asked 9 of the 10 statements: item 5 ("functions well integrated") was not asked.
# Scoring: positively worded items contribute (answer - 1), negatively worded items (5 - answer),
# so each item contributes 0-4 points. With 9 items the maximum is 36 points, so the sum is
# multiplied by 100/36 instead of the usual 2.5 (approach of Lewis & Sauro 2017, "Can I leave this one out?").

# Store the positively worded SUS items (agreement = good usability)
sus_pos <- c("sus1", "sus3", "sus7", "sus9")

# Store the negatively worded SUS items (agreement = bad usability)
sus_neg <- c("sus2", "sus4", "sus6", "sus8", "sus10")

# Compute each respondent's points on the positive items (answer minus 1)
contrib_pos <- d[sus_pos] - 1

# Compute each respondent's points on the negative items (5 minus answer)
contrib_neg <- 5 - d[sus_neg]

# Put both into one table and restore the original item order 1-10
sus_contrib <- cbind(contrib_pos, contrib_neg)[sus_cols]

# Add up the points per respondent and rescale to 0-100
d$sus <- rowSums(sus_contrib) * 100 / 36

# Store the English wording of the 9 SUS statements, in item order
sus_labels <- c(
  " 1 (+) I would like to use this app frequently",
  " 2 (-) The app was unnecessarily complex",
  " 3 (+) The app was easy to use",
  " 4 (-) I would need help from a technical person",
  " 6 (-) The app had too many inconsistencies",
  " 7 (+) Most people would learn to use it very quickly",
  " 8 (-) The app was very cumbersome to use",
  " 9 (+) I felt very confident using the app",
  "10 (-) I would have needed to learn a lot first"
)

# Compute each respondent's average answer on the positive items
d$sus_mean_pos <- rowMeans(d[sus_pos])

# Compute each respondent's average answer on the negative items
d$sus_mean_neg <- rowMeans(d[sus_neg])

# Compute each respondent's average task-success score across the three tasks
d$task_mean <- rowMeans(d[c("task_account", "task_goals", "task_strategy")])


# ============================== OUTPUT ========================================

# Close any output log that is still open from an earlier run that stopped with an error
while (sink.number() > 0) sink()

# From here on, copy everything printed to the console into a text file as well (split = TRUE keeps the console output)
sink("Survey_analysis_output.txt", split = TRUE)

# Print when the analysis was run, so the log file shows which run it belongs to
cat("Survey analysis run on", format(Sys.time(), "%Y-%m-%d %H:%M"), "\n")

# ---- A. Sample ------------------------------------------------------------------
section("A. SAMPLE")

# Store the number of respondents
n <- nrow(d)

# Print which file was analysed
cat("File analysed:              ", basename(file), "\n")

# Print the number of respondents
cat("Respondents (n):            ", n, "\n")

# Print how many respondents reached the last page (4) of the survey, i.e. completed it
cat("Completed (reached page 4): ", sum(raw$last_page == 4), "of", n, "\n")

# Print the period in which answers came in (earliest and latest submission date)
cat("Field period:               ", format(min(as.Date(raw$submitted))), "to", format(max(as.Date(raw$submitted))), "\n")

# Print the median, minimum and maximum completion time in minutes (the survey announced 8-10 minutes)
cat(sprintf("Completion time (minutes):   median %.1f, min %.1f, max %.1f (announced: 8-10)\n",
            median(d$minutes), min(d$minutes), max(d$minutes)))

# Print a reminder about how far such a small sample can be generalised
cat("\nNOTE: with n =", n, "all results are descriptive. Significance tests, correlations or\n",
    "reliability measures (e.g. Cronbach's alpha) are not meaningful at this sample size.\n")


# ---- B. Respondent profile ------------------------------------------------------
section("B. RESPONDENT PROFILE")

# Print the age distribution
cat("\nAge group:\n"); show(freq_table(d$age), 0)

# Print the occupation distribution
cat("\nOccupation:\n"); show(freq_table(d$occupation), 0)

# Print where the largest part of respondents' savings is held
cat("\nWhere most savings are held (multiple answers possible):\n")
show(data.frame(Option = sav_labels,                                  # option label
                n = sapply(d[sav_cols], sum),                          # number of respondents who ticked it
                Percent = 100 * sapply(d[sav_cols], mean),             # share of respondents who ticked it
                row.names = NULL), 0)

# Print how many options each respondent ticked (the question asked for the one with the largest amount)
cat("Options ticked per respondent:", rowSums(d[sav_cols]), "\n")

# Print when respondents last compared interest rates or switched accounts
cat("\nLast compared interest rates / switched savings account:\n"); show(freq_table(d$last_compared), 0)

# Print the self-assessed understanding of saving, investing and financial products
cat("\nSelf-assessed financial understanding (1 = very poor, 5 = very good):\n")
show(likert_summary(d["fin_understanding"], "Financial understanding"))


# ---- C. Task success ----------------------------------------------------------
section("C. TASK SUCCESS (1 = not achieved, 5 = achieved without problems)")

# Store English labels for the three tasks
task_labels <- c("Create account & navigate", "Enter savings goals & budget", "Create & understand investment strategy")

# Print mean, spread and top/bottom-2-box per task
show(likert_summary(d[c("task_account", "task_goals", "task_strategy")], task_labels))

# Print how many respondents gave each score per task
cat("\nAnswer distribution (number of respondents per score):\n")
print(distribution(d[c("task_account", "task_goals", "task_strategy")], task_labels), row.names = FALSE)


# ---- D. Usability (SUS) ---------------------------------------------------------
section("D. USABILITY - SYSTEM USABILITY SCALE (9 of 10 items, rescaled to 0-100)")

# Store the 95% confidence interval of the mean SUS score
sus_ci <- ci95(d$sus)

# Print the mean SUS score with its standard deviation
cat(sprintf("Mean SUS score:     %.1f (SD %.1f)\n", mean(d$sus), sd(d$sus)))

# Print the 95% confidence interval (very wide at this n, which itself is worth reporting)
cat(sprintf("95%% CI of the mean: %.1f to %.1f (t distribution, df = %d)\n", sus_ci[1], sus_ci[2], n - 1))

# Print median and range of the SUS score
cat(sprintf("Median: %.1f, min: %.1f, max: %.1f\n", median(d$sus), min(d$sus), max(d$sus)))

# Print how many respondents score above the commonly used benchmark of 68 (average across many studies, Sauro & Lewis)
cat(sprintf("Respondents above the 68 benchmark: %d of %d\n", sum(d$sus > 68), n))

# Print the SUS score of each respondent
cat("\nSUS score per respondent:\n")
show(data.frame(Respondent = d$id, SUS = d$sus), 1)

# Print the mean answer and the mean points contributed per SUS statement
cat("\nPer statement (+ = positive wording, higher answer is better; - = negative wording, lower answer is better):\n")
show(data.frame(Statement = sus_labels,                       # statement text
                Mean_answer = colMeans(d[sus_cols]),          # average raw answer 1-5
                Mean_points = colMeans(sus_contrib),          # average contribution 0-4 (4 = best usability)
                row.names = NULL))

# Print how many respondents gave each answer per statement
cat("\nAnswer distribution per statement (number of respondents per score):\n")
print(distribution(d[sus_cols], sus_labels), row.names = FALSE)

# Print a check for "acquiescence": agreeing with both positive and negative statements, a known SUS answering error
cat("\nConsistency check (mean answer on + and - statements; agreeing with both hints at misreading the reversed items):\n")
show(data.frame(Respondent = d$id,                                       # respondent id
                Mean_pos_items = d$sus_mean_pos,                          # average agreement with positive statements
                Mean_neg_items = d$sus_mean_neg,                          # average agreement with negative statements
                Max_neg_answer = apply(d[sus_neg], 1, max),               # strongest agreement with any negative statement
                Flag = ifelse(d$sus_mean_pos >= 3.5 & apply(d[sus_neg], 1, max) >= 4,  # flag if a respondent is positive overall
                              "check", "")),                              # but still agrees strongly with a negative statement
     1)


# ---- E. Perceived value of the investment plan ----------------------------------
section("E. PERCEIVED VALUE (1 = strongly disagree / not understood, 5 = strongly agree / fully understood)")

# Store English labels for the two value questions
value_labels <- c("Suggested strategy made sense for my goals", "Understood why each product was chosen")

# Print the summary statistics
show(likert_summary(d[c("strategy_sensible", "understood_products")], value_labels))

# Print the answer distribution
cat("\nAnswer distribution:\n")
print(distribution(d[c("strategy_sensible", "understood_products")], value_labels), row.names = FALSE)


# ---- F. Willingness to pay ------------------------------------------------------
section("F. ACCEPTABLE PAYMENT MODELS (multiple answers possible)")

# Print how many respondents accept each payment model
show(data.frame(Model = pay_labels,                           # model label
                n = sapply(d[pay_cols], sum),                  # number of respondents accepting it
                Percent = 100 * sapply(d[pay_cols], mean),     # share of respondents accepting it
                row.names = NULL), 0)

# Store, per respondent, whether at least one paid model (subscription, one-off or fee on invested money) is accepted
accepts_paid <- d$pay_sub2 | d$pay_once10 | d$pay_aum

# Print how many respondents accept at least one model the user pays for
cat(sprintf("\nAccept at least one model paid by the user: %d of %d\n", sum(accepts_paid), n))

# Print how many respondents accept only the free, commission-financed model
cat(sprintf("Accept only the free (commission) model:    %d of %d\n", sum(d$pay_free & !accepts_paid), n))

# Print how many respondents accept a recurring user fee (subscription or fee on invested money)
cat(sprintf("Accept a recurring user fee (sub or 0.1%%):  %d of %d\n", sum(d$pay_sub2 | d$pay_aum), n))


# ---- G. Usage intention ---------------------------------------------------------
section("G. LIKELIHOOD OF USING THE APP FOR A REAL GOAL IN THE NEXT 6 MONTHS (1 = very unlikely, 5 = very likely)")

# Print the summary statistics
show(likert_summary(d["use_6m"], "Use within 6 months"))

# Print the answer distribution
cat("\nAnswer distribution:\n")
print(distribution(d["use_6m"], "Use within 6 months"), row.names = FALSE)


# ---- H. One line per respondent -------------------------------------------------
section("H. OVERVIEW PER RESPONDENT")

# Build a compact text of the accepted payment models per respondent (e.g. "Free, One-off 10")
pay_short <- apply(d[pay_cols], 1, function(r) paste(c("Free", "Sub 2/mo", "One-off 10", "0.1% p.a.", "Don't know")[r], collapse = ", "))

# Print one row per respondent with the key variables side by side
show(data.frame(ID = d$id,                          # respondent id
                Age = d$age,                         # age group
                Occupation = d$occupation,           # occupation
                FinUnderst = d$fin_understanding,    # self-assessed financial understanding
                Tasks_avg = d$task_mean,             # average task success
                SUS = d$sus,                         # SUS score
                Strategy = d$strategy_sensible,      # strategy made sense
                Understood = d$understood_products,  # understood product choice
                Use_6m = d$use_6m,                   # usage intention
                Pay = pay_short,                     # accepted payment models
                Minutes = d$minutes),                # completion time
     1)


# ---- I. Open-ended answers (verbatim, German) -----------------------------------
section("I. OPEN-ENDED ANSWERS (verbatim)")

# Store the English question texts for the three open questions
oe_questions <- c(oe_confusing = "What was most confusing about the app?",
                  oe_change    = "What would have to change for you to really use the app?",
                  oe_errors    = "Did you notice errors or numbers that seemed wrong?")

# Go through the three open questions one by one
for (q in names(oe_questions)) {
  cat("\n--", oe_questions[q], "--\n")                                    # print the question as a sub-header
  cat("Answered by", sum(d[[q]] != ""), "of", n, "respondents\n")         # print how many gave a non-empty answer
  for (i in seq_len(n)) {                                                 # go through the respondents one by one
    txt <- if (d[[q]][i] == "") "(no answer)" else d[[q]][i]               # use a placeholder for empty answers
    cat(paste0("\n[R", d$id[i], "] "),                                     # print the respondent id
        paste(strwrap(txt, width = 110, exdent = 5), collapse = "\n"),    # print the answer wrapped to 110 characters
        "\n")                                                              # end with a line break
  }
}

# Print a closing line so it is clear the script ran to the end
cat("\n", strrep("=", 90), "\nEnd of analysis\n", sep = "")

# Stop copying the console output into the text file and close the file
sink()

# Tell the user where the log was saved (printed after sink(), so only on the console)
cat("Output saved to:", file.path(getwd(), "Survey_analysis_output.txt"), "\n")
