contract Controller {

     
    function sweep(address targetToken) public returns (bool) {
        return targetToken.delegatecall(msg.data);
    }
}