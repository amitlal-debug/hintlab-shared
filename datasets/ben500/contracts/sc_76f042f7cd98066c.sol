contract Machine {
    address public admin;
    address public mathProcessor;

     
    function setMathProcessor(address processorAddress) public {
        require(admin == msg.sender, "Only admin can set processor");
        mathProcessor = processorAddress;
    }

     
    function computeSumWithDelegateCall(uint256 num1, uint256 num2) public {
        mathProcessor.delegatecall(abi.encodeWithSignature("add(uint256,uint256)", num1, num2));
    }
}