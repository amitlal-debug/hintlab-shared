contract keepMyEther {

     
    mapping(address => uint256) public userBalances;

     
    function withdraw() public {
         
        msg.sender.call.value(userBalances[msg.sender])();
         
        userBalances[msg.sender] = 0;
    }
}