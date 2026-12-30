#1
#1 điểm SELECT, WHERE, TOP, ORDER BY

SELECT TOP 10
    Cot1, Cot2, Cot3
FROM Bang
WHERE Cot3 > nguong
ORDER BY Cot3 DESC;



#2
#1 điểm CASE WHEN, xử lý NULL

SELECT
    Cot1, Cot2,
    CASE
        WHEN dieu_kien_1 THEN 'Nhan A'
        WHEN dieu_kien_2 THEN 'Nhan B'
        WHEN Cot IS NULL THEN 'Chua ro'
        ELSE 'Nhan khac'
    END AS TenCot
FROM Bang
WHERE CotKhac IS NOT NULL
ORDER BY Cot1 ASC;



#3
#2 điểm INNER JOIN 3 bảng, hàm tổng hợp, WHERE, GROUP BY, HAVING

SELECT
    ps.EnglishProductSubcategoryName,
    p.EnglishProductName,
    SUM(f.SalesAmount) AS TotalRevenue
FROM FactXxxSales AS f
INNER JOIN DimProduct AS p
    ON f.ProductKey = p.ProductKey
INNER JOIN DimProductSubcategory AS ps
    ON p.ProductSubcategoryKey = ps.ProductSubcategoryKey
WHERE f.OrderDateKey BETWEEN 20130101 AND 20131231
GROUP BY ps.EnglishProductSubcategoryName, p.EnglishProductName
HAVING SUM(f.SalesAmount) > nguong
ORDER BY TotalRevenue DESC;


#4
#2 điểm LEFT JOIN (anti-join hoặc tổng hợp giữ đủ bản ghi)

#Kiểu 1: giữ đủ bản ghi, không có giao dịch thì hiện 0
SELECT d.KeyCol, d.Ten, ISNULL(SUM(f.SalesAmount), 0) AS Total
FROM DimXxx AS d
LEFT JOIN FactXxx AS f ON d.KeyCol = f.KeyCol
GROUP BY d.KeyCol, d.Ten
ORDER BY Total DESC;

#Kiểu 2: anti-join, tìm cái chưa từng có giao dịch
SELECT d.KeyCol, d.Ten
FROM DimXxx AS d
LEFT JOIN FactXxx AS f ON d.KeyCol = f.KeyCol
WHERE f.KeyCol IS NULL
ORDER BY d.Ten ASC;



#5
#2 điểm Subquery + JOIN + hàm tổng hợp


SELECT p.ProductKey, p.EnglishProductName,
       SUM(f.SalesAmount) AS TotalRevenue
FROM FactXxxSales AS f
INNER JOIN DimProduct AS p ON f.ProductKey = p.ProductKey
WHERE f.ProductKey IN (
    SELECT ProductKey
    FROM FactXxxSales
    GROUP BY ProductKey
    HAVING SUM(SalesAmount) > nguong
)
GROUP BY p.ProductKey, p.EnglishProductName
ORDER BY TotalRevenue DESC;
#Biến thể: HAVING SUM(...) > (SELECT SUM(...) ... WHERE Key = 4)
#Biến thể: FROM (SELECT ... GROUP BY ... HAVING ...) AS s JOIN ...




#6
#2 điểm Hai CTE nối tiếp + LAG()/LEAD()


WITH MonthlySales AS (
    SELECT YEAR(OrderDate) AS SalesYear,
           MONTH(OrderDate) AS SalesMonth,
           SUM(SalesAmount) AS MonthlyRevenue
    FROM FactInternetSales
    WHERE YEAR(OrderDate) = 2013
    GROUP BY YEAR(OrderDate), MONTH(OrderDate)
),
Compare AS (
    SELECT SalesYear, SalesMonth, MonthlyRevenue,
        LAG(MonthlyRevenue)  OVER (ORDER BY SalesMonth) AS PrevRevenue,
        LEAD(MonthlyRevenue) OVER (ORDER BY SalesMonth) AS NextRevenue
    FROM MonthlySales
)
SELECT *, MonthlyRevenue - PrevRevenue AS Growth
FROM Compare
ORDER BY SalesMonth ASC;

WITH MonthlySales AS (
    SELECT
        d.CalendarYear AS SalesYear,
        d.MonthNumberOfYear AS SalesMonth,
        d.EnglishMonthName AS MonthName,
        SUM(f.SalesAmount) AS MonthlyRevenue
    FROM FactResellerSales AS f
    INNER JOIN DimDate AS d
        ON f.OrderDateKey = d.DateKey
    WHERE d.CalendarYear = 2013
    GROUP BY d.CalendarYear, d.MonthNumberOfYear, d.EnglishMonthName
),
CumulativeSales AS (
    SELECT
        SalesYear,
        SalesMonth,
        MonthName,
        MonthlyRevenue,
        SUM(MonthlyRevenue) OVER (
            PARTITION BY SalesYear
            ORDER BY SalesMonth
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS CumulativeRevenue
    FROM MonthlySales
)
SELECT
    SalesYear,
    SalesMonth,
    MonthName,
    MonthlyRevenue,
    CumulativeRevenue
FROM CumulativeSales
ORDER BY SalesMonth ASC;