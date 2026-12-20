import great_expectations as gx
import pandas as pd
from typing import Literal
from great_expectations.checkpoint import ValidationAction

class CountAction(ValidationAction):
    type: Literal["count_action"] = "count_action"
    def run(self, checkpoint_result, action_context=None):
        print("action", self.name, bool(checkpoint_result.success))
        return {"recorded_success":bool(checkpoint_result.success)}

def run():
    context=gx.get_context(mode="ephemeral")
    source=context.data_sources.add_pandas("orders_source")
    asset=source.add_dataframe_asset(name="orders")
    definition=asset.add_batch_definition_whole_dataframe("snapshot")
    suite=context.suites.add(gx.ExpectationSuite(name="orders_v1"))
    suite.add_expectation(gx.expectations.ExpectColumnValuesToNotBeNull(column="order_id"))
    suite.add_expectation(gx.expectations.ExpectColumnValuesToBeUnique(column="order_id"))
    vd=context.validation_definitions.add(gx.ValidationDefinition(name="orders_validation",data=definition,suite=suite))
    cp=context.checkpoints.add(gx.Checkpoint(name="orders_checkpoint",validation_definitions=[vd],actions=[CountAction(name="console_evidence")]))
    for name,ids in [("clean",[1,2]),("duplicate",[1,1])]:
        result=cp.run(batch_parameters={"dataframe":pd.DataFrame({"order_id":ids})})
        print("checkpoint",name,bool(result.success))
        assert bool(result.success)==(name=="clean")
    print("GX checkpoint: 2/2 outcomes PASS")
if __name__=="__main__":run()
