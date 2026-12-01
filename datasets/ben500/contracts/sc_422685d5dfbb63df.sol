contract Escrow {

     
    mapping (address => uint) public userFunds;

     
    function claim() {
        uint userBalance = userFunds[msg.sender];
        require(userBalance > 0, "No funds available");
        bool transferSuccess = msg.sender.call.value(userBalance)();
        userFunds[msg.sender] = 0;
    }
}