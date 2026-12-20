"""Optional real GX Core 1.3.8 experiment. Synthetic records only."""
import great_expectations as gx
import pandas as pd
import numpy as np

def run():
    print("GX",gx.__version__,"pandas",pd.__version__,"numpy",np.__version__)
    context=gx.get_context(mode="ephemeral")
    source=context.data_sources.add_pandas("orders_source")
    asset=source.add_dataframe_asset(name="orders")
    definition=asset.add_batch_definition_whole_dataframe("snapshot")
    rule=gx.expectations.ExpectColumnValuesToNotBeNull(column="region")
    cases={"clean":["NORTH","SOUTH"],"null":["NORTH",None],"blank":["NORTH"," "]}
    for case,values in cases.items():
        frame=pd.DataFrame({"region":values})
        batch=definition.get_batch(batch_parameters={"dataframe":frame})
        result=batch.validate(rule)
        print(case, result.success, result.result["element_count"],result.result["unexpected_count"])
        assert bool(result.success)==(case!="null")
        assert result.result["element_count"]==2
        assert result.result["unexpected_count"]==(case=="null")
    print("GX lab: 3/3 cases PASS")
if __name__=="__main__":run()
