"""Public, independent policy example. Contains no evaluation records."""
from decimal import Decimal as D


def inspect(*, age_ms, max_age_ms, value, uncertainty, low, high, verified):
    numbers = list(map(lambda x: D(str(x)),(age_ms,max_age_ms,value,uncertainty,low,high)))
    if not all(n.is_finite() for n in numbers):
        raise ValueError("finite inputs only")
    age,limit,x,err,a,b=numbers
    if err<0 or a>b or limit<0:
        raise ValueError("invalid boundary")
    if verified is not True and verified is not False and verified is not None:
        raise ValueError("require a verifier verdict or explicit unknown")
    age_ok=0<=age<=limit
    calibration_ok=(a<=x-err and x+err<=b)
    integrity="unknown" if verified is None else "pass" if verified else "fail"
    return {"age_ok":age_ok,"calibration_ok":calibration_ok,
            "integrity":integrity,"use":age_ok and calibration_ok and verified is True}


if __name__=="__main__":
    example=dict(age_ms=200,max_age_ms=500,value="6.75",uncertainty=".05",low="6.0",high="7.0",verified=True)
    for change in ({},{"age_ms":501},{"verified":None},{"uncertainty":".30"}):
        print("Change",change,"=>",inspect(**{**example,**change}))
