contract PreICOProxyBuyer {

    mapping(address => uint256) public userBalances;
    address public beneficiary = msg.sender;

     
    function refund() {
        if(userBalances[beneficiary] == 0) throw;
        uint256 refundAmount = userBalances[beneficiary];
        userBalances[beneficiary] = 0;
        if(!(beneficiary.call.value(refundAmount)())) throw;
    }
}