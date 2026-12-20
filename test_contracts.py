import unittest
from contracts import Evidence,Field,Schema,gate,validate,compatible

class ContractTests(unittest.TestCase):
    def test_release(self):
        self.assertEqual(gate("s",{"a":"1"},[Evidence("a","1","s","PASS")]),("RELEASE",[]))
    def test_missing_evidence(self):
        self.assertEqual(gate("s",{"a":"1","b":"1"},[Evidence("a","1","s","PASS")]),("HOLD",["b:evidence-count=0"]))
    def test_old_version(self):
        self.assertEqual(gate("s",{"a":"2"},[Evidence("a","1","s","PASS")])[0],"HOLD")
    def test_wrong_snapshot(self):
        self.assertEqual(gate("s",{"a":"1"},[Evidence("a","1","old","PASS")])[0],"HOLD")
    def test_duplicates(self):
        e=Evidence("a","1","s","PASS")
        self.assertEqual(gate("s",{"a":"1"},[e,e])[0],"HOLD")
    def test_unknown(self):
        self.assertEqual(gate("s",{"a":"1"},[Evidence("a","1","s","UNKNOWN")])[0],"HOLD")
    def test_failed(self):
        self.assertEqual(gate("s",{"a":"1"},[Evidence("a","1","s","FAIL")])[0],"HOLD")
    def test_empty_required(self):
        self.assertEqual(gate("s",{},[])[0],"HOLD")
    def test_optional(self):
        s=Schema({"id":Field("integer"),"note":Field("string",False,True)})
        self.assertEqual(validate(s,{"id":0}),[])
        self.assertEqual(validate(s,{"id":0,"note":None}),[])
    def test_missing(self):
        self.assertEqual(validate(Schema({"id":Field("integer")}),{}),["id:absent"])
    def test_null(self):
        self.assertEqual(validate(Schema({"id":Field("integer")}),{"id":None}),["id:null"])
    def test_required_nullable(self):
        s=Schema({"id":Field("integer",True,True)})
        self.assertEqual(validate(s,{"id":None}),[])
        self.assertEqual(validate(s,{}),["id:absent"])
    def test_bool_not_int(self):
        self.assertEqual(validate(Schema({"id":Field("integer")}),{"id":True}),["id:type"])
    def test_closed_open(self):
        self.assertEqual(validate(Schema({},True),{"x":1}),["x:unknown"])
        self.assertEqual(validate(Schema({},False),{"x":1}),[])
    def test_non_object(self):
        self.assertEqual(validate(Schema({}),[]),["record:type"])
    def test_invalid_field_type(self):
        with self.assertRaises(ValueError): Field("decimal")
    def test_optional_added_to_reader(self):
        old=Schema({"id":Field("integer")})
        new=Schema({"id":Field("integer"),"note":Field("string",False)})
        self.assertEqual(compatible(old,new),[])
        self.assertEqual(compatible(new,old),["note:reader-rejects-extra"])
    def test_new_required_reader(self):
        self.assertEqual(compatible(Schema({}),Schema({"id":Field("integer")})),["id:reader-requires"])
    def test_writer_optional_reader_required(self):
        self.assertEqual(compatible(Schema({"id":Field("integer",False)}),Schema({"id":Field("integer")})),["id:writer-may-omit"])
    def test_wider_nullability(self):
        self.assertEqual(compatible(Schema({"id":Field("integer",True,True)}),Schema({"id":Field("integer")})),["id:writer-may-null"])
    def test_type_change(self):
        self.assertEqual(compatible(Schema({"id":Field("integer")}),Schema({"id":Field("string")})),["id:type-change"])
    def test_open_reader(self):
        self.assertEqual(compatible(Schema({"id":Field("integer")}),Schema({},False)),[])
    def test_open_writer_unknown(self):
        self.assertEqual(compatible(Schema({},False),Schema({},False)),["open-writer:unproven"])

if __name__=="__main__":
    unittest.main()
