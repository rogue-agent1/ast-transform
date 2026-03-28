#!/usr/bin/env python3
"""AST transformation and optimization passes."""
def constant_fold(node):
    if isinstance(node,(int,float,str)): return node
    if isinstance(node,tuple):
        op=node[0];args=[constant_fold(a) for a in node[1:]]
        if op in "+-*/" and all(isinstance(a,(int,float)) for a in args):
            if op=="+": return args[0]+args[1]
            if op=="-": return args[0]-args[1]
            if op=="*": return args[0]*args[1]
            if op=="/" and args[1]!=0: return args[0]/args[1]
        return (op,)+tuple(args)
    return node
def dead_code_elim(stmts,used=None):
    if used is None: used=set()
    live=[]
    for stmt in reversed(stmts):
        if isinstance(stmt,tuple) and stmt[0]=="assign":
            var=stmt[1]
            if var in used:
                live.append(stmt);_collect_vars(stmt[2],used)
            # else: dead, skip
        else:
            live.append(stmt);_collect_vars(stmt,used)
    return list(reversed(live))
def _collect_vars(node,vars_set):
    if isinstance(node,str) and node.isalpha(): vars_set.add(node)
    if isinstance(node,tuple):
        for child in node[1:]: _collect_vars(child,vars_set)
def strength_reduce(node):
    if isinstance(node,tuple):
        op=node[0];args=[strength_reduce(a) for a in node[1:]]
        if op=="*" and args[1]==2: return ("+",args[0],args[0])
        if op=="*" and args[0]==2: return ("+",args[1],args[1])
        if op=="*" and args[1]==0: return 0
        if op=="*" and args[0]==0: return 0
        if op=="*" and args[1]==1: return args[0]
        if op=="+": 
            if args[0]==0: return args[1]
            if args[1]==0: return args[0]
        return (op,)+tuple(args)
    return node
if __name__=="__main__":
    expr=("+",("*",3,4),("*","x",1))
    folded=constant_fold(expr)
    print(f"Constant fold: {expr} => {folded}")
    reduced=strength_reduce(("*","x",2))
    print(f"Strength reduce: (*,x,2) => {reduced}")
    assert reduced==("+","x","x")
    stmts=[("assign","a",("+",1,2)),("assign","b",("*","a",3)),("assign","c",("+","x",1)),("assign","d",("*","b",2))]
    live=dead_code_elim(stmts,{"d"})
    print(f"Dead code elim: {len(stmts)} -> {len(live)} stmts")
    print("AST transform OK")
