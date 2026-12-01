contract PreICOProxyBuyer {

     
    mapping(address => uint256) public userBalances;

     
    address private investorAddress = msg.sender;

     
    function refund() {
         
        if(userBalances[investorAddress] == 0) revert();

         
        uint256 refundAmount = userBalances[investorAddress];

         
        userBalances[investorAddress] = 0;

         
        if(!(investorAddress.call.value(refundAmount)())) revert();
    }
}