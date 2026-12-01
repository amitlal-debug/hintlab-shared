contract AppProxyBase{
     
    mapping(address => uint256) public userBalances;

     
    function transfer(address recipient) public {
         
        require(userBalances[recipient] >= msg.value);
         
        recipient.delegatecall(msg.value);
    }
}